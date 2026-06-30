/*============================================================================
 *  fileio.c —— 功能模块⑤：数据与系统（文件读写持久化）实现
 *  ---------------------------------------------------------------------------
 *  报表导出：把全量单车与点位负载汇总写入本地文件；
 *  启动载入：从文件读回历史数据，重建哈希表与点位链表。
 *==========================================================================*/

#include <stdio.h>
#include "fileio.h"

/* 9. 报表导出：把全量单车与点位负载写入本地文件 */
void exportReport(BikeSystem *sys)
{
    FILE *fp = fopen(DATA_FILE, "w");
    if (fp == NULL) { printf("  [失败] 无法写入文件 %s。\n", DATA_FILE); return; }

    /* 第一行：单车总数；随后每行一辆车：id point status */
    fprintf(fp, "%d\n", sys->bikeCount);
    for (int i = 0; i < HASH_SIZE; i++) {
        if (sys->table[i].slot == USED) {
            fprintf(fp, "%d %d %d\n",
                    sys->table[i].id, sys->table[i].point, sys->table[i].status);
        }
    }
    /* 附：点位负载汇总 */
    fprintf(fp, "# 点位负载汇总\n");
    for (int i = 0; i < POINT_NUM; i++)
        fprintf(fp, "# 点位 %d : %d 辆\n", i, listCount(sys, i));

    fclose(fp);
    printf("  [成功] 报表已导出到 %s（共 %d 辆单车）。\n", DATA_FILE, sys->bikeCount);
}

/* 从文件载入数据；成功返回载入数量，文件不存在返回 -1 */
int loadFromFile(BikeSystem *sys)
{
    FILE *fp = fopen(DATA_FILE, "r");
    if (fp == NULL) return -1;
    int n = 0;
    if (fscanf(fp, "%d", &n) != 1) { fclose(fp); return -1; }
    int id, point, status, loaded = 0;
    for (int i = 0; i < n; i++) {
        if (fscanf(fp, "%d %d %d", &id, &point, &status) != 3) break;
        if (point < 0 || point >= POINT_NUM) continue;
        if (hashFind(sys, id) != -1) continue;          /* 跳过重复 */
        hashInsert(sys, id, point, status);
        listPushBack(sys, point, id);
        sys->bikeCount++;
        loaded++;
    }
    fclose(fp);
    return loaded;
}
