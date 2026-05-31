/* ============================================================
 * analytics.c - 行銷成效分析引擎
 *
 * 功能：根據合作數據計算 ROI、平均互動率、最佳網紅等指標
 *
 * 編譯：gcc analytics.c -o analytics.exe
 * 用法：analytics.exe <campaign_data_file>
 *
 * 輸入檔格式（每行）：
 *   influencer_name,reach,likes,comments,shares,cost,revenue
 *
 * 輸出：JSON 格式的成效分析結果
 * ============================================================ */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAX_CAMPAIGNS 100
#define MAX_LINE 512

typedef struct {
    char name[128];
    int reach;
    int likes;
    int comments;
    int shares;
    double cost;
    double revenue;
    double engagement_rate;
    double roi;
} CampaignResult;

/* ----------------------------------------------------------
 * 計算 ROI（投資報酬率）
 * ROI = (revenue - cost) / cost * 100
 * ---------------------------------------------------------- */
double calculate_roi(double revenue, double cost) {
    if (cost <= 0) return 0.0;
    return (revenue - cost) / cost * 100.0;
}

/* ----------------------------------------------------------
 * 計算單篇貼文互動率
 * Engagement = (likes + comments + shares) / reach * 100
 * ---------------------------------------------------------- */
double calculate_engagement(int reach, int likes, int comments, int shares) {
    if (reach <= 0) return 0.0;
    return (double)(likes + comments + shares) / (double)reach * 100.0;
}

/* ----------------------------------------------------------
 * 載入合作數據
 * ---------------------------------------------------------- */
int load_campaigns(const char *filepath, CampaignResult *list) {
    FILE *fp = fopen(filepath, "r");
    if (!fp) {
        fprintf(stderr, "Cannot open file: %s\n", filepath);
        return 0;
    }

    char line[MAX_LINE];
    int count = 0;

    /* 跳過標題行 */
    if (fgets(line, MAX_LINE, fp) == NULL) {
        fclose(fp);
        return 0;
    }

    while (fgets(line, MAX_LINE, fp) != NULL && count < MAX_CAMPAIGNS) {
        line[strcspn(line, "\r\n")] = '\0';
        if (strlen(line) == 0) continue;

        CampaignResult *c = &list[count];
        char *token;
        int field = 0;

        token = strtok(line, ",");
        while (token != NULL && field < 7) {
            switch (field) {
                case 0: strncpy(c->name, token, 127); c->name[127] = '\0'; break;
                case 1: c->reach = atoi(token); break;
                case 2: c->likes = atoi(token); break;
                case 3: c->comments = atoi(token); break;
                case 4: c->shares = atoi(token); break;
                case 5: c->cost = atof(token); break;
                case 6: c->revenue = atof(token); break;
            }
            token = strtok(NULL, ",");
            field++;
        }

        c->engagement_rate = calculate_engagement(c->reach, c->likes,
                                                  c->comments, c->shares);
        c->roi = calculate_roi(c->revenue, c->cost);
        count++;
    }

    fclose(fp);
    return count;
}

/* ----------------------------------------------------------
 * 主函式
 * ---------------------------------------------------------- */
int main(int argc, char *argv[]) {
    const char *filepath = (argc >= 2) ? argv[1] : "../data/campaigns.csv";

    CampaignResult list[MAX_CAMPAIGNS];
    int n = load_campaigns(filepath, list);
    if (n == 0) {
        printf("{\"error\":\"No campaign data\"}\n");
        return 1;
    }

    /* 計算總和與平均 */
    double total_cost = 0, total_revenue = 0;
    double total_engagement = 0;
    int total_reach = 0, total_likes = 0;
    int best_idx = 0;
    double best_roi = -999999;

    for (int i = 0; i < n; i++) {
        total_cost      += list[i].cost;
        total_revenue   += list[i].revenue;
        total_engagement += list[i].engagement_rate;
        total_reach     += list[i].reach;
        total_likes     += list[i].likes;
        if (list[i].roi > best_roi) {
            best_roi = list[i].roi;
            best_idx = i;
        }
    }

    double overall_roi = calculate_roi(total_revenue, total_cost);
    double avg_engagement = total_engagement / n;

    /* 輸出 JSON */
    printf("{");
    printf("\"summary\":{");
    printf("\"total_campaigns\":%d,", n);
    printf("\"total_cost\":%.2f,", total_cost);
    printf("\"total_revenue\":%.2f,", total_revenue);
    printf("\"overall_roi\":%.2f,", overall_roi);
    printf("\"total_reach\":%d,", total_reach);
    printf("\"total_likes\":%d,", total_likes);
    printf("\"avg_engagement_rate\":%.2f,", avg_engagement);
    printf("\"best_performer\":\"%s\"", list[best_idx].name);
    printf("},");
    printf("\"campaigns\":[");
    for (int i = 0; i < n; i++) {
        printf("{");
        printf("\"name\":\"%s\",", list[i].name);
        printf("\"reach\":%d,", list[i].reach);
        printf("\"engagement_rate\":%.2f,", list[i].engagement_rate);
        printf("\"cost\":%.2f,", list[i].cost);
        printf("\"revenue\":%.2f,", list[i].revenue);
        printf("\"roi\":%.2f", list[i].roi);
        printf("}");
        if (i < n - 1) printf(",");
    }
    printf("]");
    printf("}\n");

    return 0;
}
