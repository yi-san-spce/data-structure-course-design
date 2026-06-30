/*============================================================================
 *  analysis.c —— 功能模块③：检索与分析 实现
 *  ---------------------------------------------------------------------------
 *  按 ID 哈希检索（O(1) 命中）；点位负载分析：先遍历各点位链表统计车辆数，
 *  再用快速排序按饱和度降序排行，并标记空点位 / 爆满点位。
 *==========================================================================*/

#include <stdio.h>
#include "analysis.h"

/* 2. 按 ID 哈希检索 */
void searchBike(BikeSystem *sys)
{
    int id;
    printf("\n--- 按 ID 哈希检索 ---\n");
    if (!readInt("请输入要查询的车辆 ID（q 取消）：", 1, 999999999, &id)) return;
    int pos = hashFind(sys, id);
    if (pos == -1) { printf("  [结果] 未找到车辆 %d。\n", id); return; }
    HashSlot *b = &sys->table[pos];
    printf("  [命中] 车辆 %d | 停放点位：%d | 状态：%s | 槽位下标：%d\n",
           b->id, b->point, STATUS_NAME[b->status], pos);
}

/*------------------------- 负载分析（快速排序）---------------------------*/

/* 点位负载记录 */
typedef struct { int point; int count; } Load;

/* 快速排序的分区：按 count 降序。返回基准归位下标 */
static int partitionDesc(Load a[], int low, int high)
{
    Load pivot = a[low];               /* 取首元素为基准 */
    while (low < high) {
        while (low < high && a[high].count <= pivot.count) high--;
        a[low] = a[high];
        while (low < high && a[low].count >= pivot.count) low++;
        a[high] = a[low];
    }
    a[low] = pivot;
    return low;
}

/* 快速排序：按饱和度（车辆数）降序排列 */
static void quickSortDesc(Load a[], int low, int high)
{
    if (low < high) {
        int p = partitionDesc(a, low, high);
        quickSortDesc(a, low, p - 1);
        quickSortDesc(a, p + 1, high);
    }
}

/* 7. 点位负载分析：统计 + 快排排行 + 标记空/爆满 */
void analyzeLoad(BikeSystem *sys)
{
    Load loads[POINT_NUM];
    for (int i = 0; i < POINT_NUM; i++) {
        loads[i].point = i;
        loads[i].count = listCount(sys, i);
    }
    quickSortDesc(loads, 0, POINT_NUM - 1);

    printf("\n=========== 点位负载排行（按车辆数降序）===========\n");
    printf("  排名  点位编号  车辆数  状态标记\n");
    printf("  ------------------------------------------------\n");
    for (int i = 0; i < POINT_NUM; i++) {
        const char *mark = "正常";
        if (loads[i].count == 0) mark = "⚠ 空点位";
        else if (loads[i].count >= FULL_LINE) mark = "⚠ 爆满";
        printf("  %3d   %6d    %5d   %s\n",
               i + 1, loads[i].point, loads[i].count, mark);
    }
    printf("  ------------------------------------------------\n");
    printf("  在册单车总数：%d   哈希表装填因子：%.2f\n",
           sys->bikeCount, loadFactor(sys));
}
