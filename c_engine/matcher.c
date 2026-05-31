/* ============================================================
 * matcher.c v2 - 網紅匹配核心引擎（台灣本地化版本）
 *
 * 功能：讀取 influencers.csv，根據商家需求計算每位網紅的
 *      匹配分數 (Matching Score)，排序後輸出 Top N 推薦
 *
 * v2 升級重點：
 *   1. 加入「平台匹配加成」(IG/TikTok/YouTube/Threads)
 *   2. 加入「在地加成」(台灣創作者 +5 分)
 *   3. 加入「樣品/分潤偏好過濾」
 *   4. 評分公式改為 6 項加權因子
 *
 * 編譯：gcc matcher.c -o matcher.exe
 * 用法：matcher.exe <category> <min_followers> <max_followers> <top_n> [platform] [need_samples] [need_commission]
 * 範例：matcher.exe beauty 5000 50000 5 Instagram 1 0
 *
 * 輸出：JSON 格式（讓 Python 後端讀取）
 *
 * 匹配公式 v2：
 *   Score = 0.35 × Category相似度
 *         + 0.25 × Engagement Rate (互動率)
 *         + 0.15 × Follower Fit (粉絲適配度)
 *         + 0.10 × Platform Match (平台匹配)
 *         + 0.10 × Local Bonus (台灣在地加成)
 *         + 0.05 × Activity (活躍度)
 *   若創作者不符合樣品/分潤需求 → 扣 20 分
 * ============================================================ */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

#define MAX_INFLUENCERS 300
#define MAX_LINE 2048
#define MAX_FIELDS 20

/* 網紅資料結構（v2 擴充版） */
typedef struct {
    int id;
    char name[128];
    char name_en[128];
    char platform[32];
    int followers;
    int avg_likes;
    char category[64];
    char hashtags[256];
    char location[64];
    char email[128];
    int posts_per_week;
    char language[16];
    char tone[32];
    int delivery_days;
    int accepts_samples;
    int accepts_commission;
    char tags[256];
    double engagement_rate;
    double match_score;
} Influencer;

/* ----------------------------------------------------------
 * 字串小寫化
 * ---------------------------------------------------------- */
void to_lowercase(char *str) {
    for (int i = 0; str[i]; i++)
        str[i] = tolower((unsigned char)str[i]);
}

/* ----------------------------------------------------------
 * 類別相似度 (0~1)
 * ---------------------------------------------------------- */
double calc_category_similarity(const char *query, const char *hashtags, const char *tags) {
    if (strlen(query) == 0) return 0.5;

    char q[256], h[256], t[256];
    strncpy(q, query, 255);    q[255] = 0;
    strncpy(h, hashtags, 255); h[255] = 0;
    strncpy(t, tags, 255);     t[255] = 0;
    to_lowercase(q);
    to_lowercase(h);
    /* 標籤是中文不需小寫化 */

    int total = 0, matched = 0;
    char q_copy[256];
    strncpy(q_copy, q, 255);
    char *token = strtok(q_copy, " ,;");
    while (token != NULL) {
        total++;
        if (strstr(h, token) != NULL || strstr(t, token) != NULL)
            matched++;
        token = strtok(NULL, " ,;");
    }
    if (total == 0) return 0.0;
    return (double)matched / (double)total;
}

/* ----------------------------------------------------------
 * 平台匹配 (0 或 1)
 * 若需求平台 == 創作者平台 → 1.0
 * 若需求為空（不限平台） → 0.7（中性）
 * ---------------------------------------------------------- */
double calc_platform_match(const char *required_platform, const char *creator_platform) {
    if (strlen(required_platform) == 0 || strcmp(required_platform, "any") == 0)
        return 0.7;
    char r[32], c[32];
    strncpy(r, required_platform, 31); r[31] = 0;
    strncpy(c, creator_platform, 31);  c[31] = 0;
    to_lowercase(r); to_lowercase(c);
    if (strstr(c, r) != NULL || strstr(r, c) != NULL) return 1.0;
    return 0.3;  /* 平台不符但不是完全不能用 */
}

/* ----------------------------------------------------------
 * 在地加成 ── 台灣城市 → 1.0；海外 → 0.5
 * ---------------------------------------------------------- */
double calc_local_bonus(const char *location) {
    const char *tw_cities[] = {
        "Taipei", "New Taipei", "Taoyuan", "Taichung", "Tainan",
        "Kaohsiung", "Hsinchu", "Keelung", "Chiayi", "Hualien",
        "Yilan", "Pingtung", "Yunlin", "Miaoli", "Changhua",
        "Nantou", "Taitung", "Penghu", "Kinmen", "Lienchiang",
        "Taiwan", NULL
    };
    for (int i = 0; tw_cities[i]; i++) {
        if (strstr(location, tw_cities[i]) != NULL) return 1.0;
    }
    return 0.4;
}

/* ----------------------------------------------------------
 * 粉絲數適配度
 * ---------------------------------------------------------- */
double calc_follower_fit(int followers, int min_f, int max_f) {
    if (followers >= min_f && followers <= max_f) return 1.0;
    if (followers < min_f) {
        if (min_f == 0) return 0.5;
        return (double)followers / (double)min_f;
    }
    double ratio = (double)max_f / (double)followers;
    return ratio < 0.3 ? 0.3 : ratio;
}

/* ----------------------------------------------------------
 * 互動率正規化（10% = 滿分）
 * ---------------------------------------------------------- */
double normalize_engagement(double rate) {
    double n = rate / 0.10;
    if (n > 1.0) n = 1.0;
    if (n < 0.0) n = 0.0;
    return n;
}

/* ----------------------------------------------------------
 * 最終匹配分數 (0~100)
 * ---------------------------------------------------------- */
double calculate_score(Influencer *inf, const char *category,
                       int min_f, int max_f, const char *platform,
                       int need_samples, int need_commission) {
    double cat_sim = calc_category_similarity(category, inf->hashtags, inf->tags);

    /* 類別完全相符再加成 */
    char cat_l[64], inf_cat_l[64];
    strncpy(cat_l, category, 63); cat_l[63] = 0; to_lowercase(cat_l);
    strncpy(inf_cat_l, inf->category, 63); inf_cat_l[63] = 0; to_lowercase(inf_cat_l);
    if (strlen(cat_l) > 0 &&
        (strstr(inf_cat_l, cat_l) != NULL || strstr(cat_l, inf_cat_l) != NULL))
        cat_sim = (cat_sim + 1.0) / 2.0;

    double eng_norm   = normalize_engagement(inf->engagement_rate);
    double fol_fit    = calc_follower_fit(inf->followers, min_f, max_f);
    double plat_match = calc_platform_match(platform, inf->platform);
    double local      = calc_local_bonus(inf->location);
    double activity   = (double)inf->posts_per_week / 7.0;
    if (activity > 1.0) activity = 1.0;

    /* 加權公式 (合計 = 1.0) */
    double score = 0.35 * cat_sim
                 + 0.25 * eng_norm
                 + 0.15 * fol_fit
                 + 0.10 * plat_match
                 + 0.10 * local
                 + 0.05 * activity;
    score *= 100.0;

    /* 偏好不符合 → 扣分 */
    if (need_samples == 1 && inf->accepts_samples == 0) score -= 20.0;
    if (need_commission == 1 && inf->accepts_commission == 0) score -= 15.0;
    if (score < 0) score = 0;

    return score;
}

/* ----------------------------------------------------------
 * 載入 CSV
 * ---------------------------------------------------------- */
int load_influencers(const char *filepath, Influencer *list) {
    FILE *fp = fopen(filepath, "r");
    if (!fp) {
        fprintf(stderr, "Cannot open file: %s\n", filepath);
        return 0;
    }
    char line[MAX_LINE];
    int count = 0;
    if (fgets(line, MAX_LINE, fp) == NULL) { fclose(fp); return 0; }

    while (fgets(line, MAX_LINE, fp) != NULL && count < MAX_INFLUENCERS) {
        line[strcspn(line, "\r\n")] = '\0';
        if (strlen(line) == 0) continue;

        Influencer *inf = &list[count];
        memset(inf, 0, sizeof(Influencer));
        char *token;
        int field = 0;

        /* 欄位順序: id,name,name_en,platform,followers,avg_likes,category,
                     hashtags,location,email,posts_per_week,language,tone,
                     delivery_days,accepts_samples,accepts_commission,tags */
        token = strtok(line, ",");
        while (token != NULL && field < 17) {
            switch (field) {
                case 0:  inf->id = atoi(token); break;
                case 1:  strncpy(inf->name, token, 127); break;
                case 2:  strncpy(inf->name_en, token, 127); break;
                case 3:  strncpy(inf->platform, token, 31); break;
                case 4:  inf->followers = atoi(token); break;
                case 5:  inf->avg_likes = atoi(token); break;
                case 6:  strncpy(inf->category, token, 63); break;
                case 7:  strncpy(inf->hashtags, token, 255); break;
                case 8:  strncpy(inf->location, token, 63); break;
                case 9:  strncpy(inf->email, token, 127); break;
                case 10: inf->posts_per_week = atoi(token); break;
                case 11: strncpy(inf->language, token, 15); break;
                case 12: strncpy(inf->tone, token, 31); break;
                case 13: inf->delivery_days = atoi(token); break;
                case 14: inf->accepts_samples = atoi(token); break;
                case 15: inf->accepts_commission = atoi(token); break;
                case 16: strncpy(inf->tags, token, 255); break;
            }
            token = strtok(NULL, ",");
            field++;
        }

        if (inf->followers > 0)
            inf->engagement_rate = (double)inf->avg_likes / (double)inf->followers;
        count++;
    }
    fclose(fp);
    return count;
}

/* 排序比較 */
int compare_score(const void *a, const void *b) {
    double diff = ((Influencer *)b)->match_score - ((Influencer *)a)->match_score;
    if (diff > 0) return 1;
    if (diff < 0) return -1;
    return 0;
}

/* JSON escape */
void json_escape(const char *src, char *dst, size_t dst_size) {
    size_t j = 0;
    for (size_t i = 0; src[i] && j < dst_size - 2; i++) {
        if (src[i] == '"' || src[i] == '\\') {
            if (j < dst_size - 3) {
                dst[j++] = '\\';
                dst[j++] = src[i];
            }
        } else {
            dst[j++] = src[i];
        }
    }
    dst[j] = '\0';
}

/* ----------------------------------------------------------
 * Main
 * ---------------------------------------------------------- */
int main(int argc, char *argv[]) {
    if (argc < 5) {
        fprintf(stderr,
            "Usage: %s <category> <min_followers> <max_followers> <top_n> [platform] [need_samples] [need_commission]\n",
            argv[0]);
        return 1;
    }
    const char *category = argv[1];
    int min_followers    = atoi(argv[2]);
    int max_followers    = atoi(argv[3]);
    int top_n            = atoi(argv[4]);
    const char *platform = (argc >= 6) ? argv[5] : "";
    int need_samples     = (argc >= 7) ? atoi(argv[6]) : 0;
    int need_commission  = (argc >= 8) ? atoi(argv[7]) : 0;
    if (top_n <= 0) top_n = 5;

    Influencer list[MAX_INFLUENCERS];
    int n = load_influencers("../data/influencers.csv", list);
    if (n == 0) n = load_influencers("data/influencers.csv", list);
    if (n == 0) n = load_influencers("./data/influencers.csv", list);
    if (n == 0) {
        fprintf(stderr, "No influencers loaded.\n");
        printf("[]\n");
        return 1;
    }

    for (int i = 0; i < n; i++) {
        list[i].match_score = calculate_score(&list[i], category,
                                              min_followers, max_followers,
                                              platform, need_samples, need_commission);
    }
    qsort(list, n, sizeof(Influencer), compare_score);

    if (top_n > n) top_n = n;
    printf("[");
    for (int i = 0; i < top_n; i++) {
        char name_e[256], name_en_e[256], hash_e[512], tags_e[512];
        json_escape(list[i].name, name_e, sizeof(name_e));
        json_escape(list[i].name_en, name_en_e, sizeof(name_en_e));
        json_escape(list[i].hashtags, hash_e, sizeof(hash_e));
        json_escape(list[i].tags, tags_e, sizeof(tags_e));

        printf("{");
        printf("\"id\":%d,", list[i].id);
        printf("\"name\":\"%s\",", name_e);
        printf("\"name_en\":\"%s\",", name_en_e);
        printf("\"platform\":\"%s\",", list[i].platform);
        printf("\"followers\":%d,", list[i].followers);
        printf("\"avg_likes\":%d,", list[i].avg_likes);
        printf("\"category\":\"%s\",", list[i].category);
        printf("\"hashtags\":\"%s\",", hash_e);
        printf("\"location\":\"%s\",", list[i].location);
        printf("\"email\":\"%s\",", list[i].email);
        printf("\"posts_per_week\":%d,", list[i].posts_per_week);
        printf("\"language\":\"%s\",", list[i].language);
        printf("\"tone\":\"%s\",", list[i].tone);
        printf("\"delivery_days\":%d,", list[i].delivery_days);
        printf("\"accepts_samples\":%d,", list[i].accepts_samples);
        printf("\"accepts_commission\":%d,", list[i].accepts_commission);
        printf("\"tags\":\"%s\",", tags_e);
        printf("\"engagement_rate\":%.4f,", list[i].engagement_rate);
        printf("\"match_score\":%.2f", list[i].match_score);
        printf("}");
        if (i < top_n - 1) printf(",");
    }
    printf("]\n");

    return 0;
}
