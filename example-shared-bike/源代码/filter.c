/*============================================================================
 *  filter.c —— 功能模块④：数据筛选 实现
 *  ---------------------------------------------------------------------------
 *  遍历哈希表，按车辆状态筛选并列出全部故障车或全部空闲可租车。
 *==========================================================================*/

#include <stdio.h>
#include "filter.h"

/* 8. 筛选故障车 / 空闲可租车 */
void filterBikes(BikeSystem *sys)
{
    int op;
    printf("\n--- 数据筛选 ---\n");
    printf("  1) 全部故障车辆   2) 全部空闲可租车\n");
    if (!readInt("请选择筛选类型（q 取消）：", 1, 2, &op)) return;

    int target = (op == 1) ? BROKEN : IDLE;
    int found = 0;
    printf("  车辆ID    停放点位   状态\n");
    printf("  ----------------------------\n");
    for (int i = 0; i < HASH_SIZE; i++) {
        if (sys->table[i].slot == USED && sys->table[i].status == target) {
            printf("  %-8d  %-8d   %s\n",
                   sys->table[i].id, sys->table[i].point,
                   STATUS_NAME[sys->table[i].status]);
            found++;
        }
    }
    printf("  ----------------------------\n");
    if (found == 0) printf("  [结果] 没有符合条件的车辆。\n");
    else printf("  [结果] 共筛选出 %d 辆。\n", found);
}
