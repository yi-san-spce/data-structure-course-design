/*============================================================================
 *  rental.c —— 功能模块②：租还车业务 实现
 *  ---------------------------------------------------------------------------
 *  市民租车（仅空闲车可租，状态置租借）、市民还车（恢复空闲，支持跨点位归还
 *  并迁移点位链表）。
 *==========================================================================*/

#include <stdio.h>
#include "rental.h"

/* 5. 市民租车 */
void rentBike(BikeSystem *sys)
{
    int id;
    printf("\n--- 市民租车 ---\n");
    if (!readInt("请输入要租借的车辆 ID（q 取消）：", 1, 999999999, &id)) return;
    int pos = hashFind(sys, id);
    if (pos == -1) { printf("  [失败] 车辆 %d 不存在。\n", id); return; }
    if (sys->table[pos].status != IDLE) {
        printf("  [失败] 车辆 %d 当前状态为「%s」，不可租借。\n",
               id, STATUS_NAME[sys->table[pos].status]);
        return;
    }
    sys->table[pos].status = RENTED;
    printf("  [成功] 车辆 %d 已租出，状态更新为租借。\n", id);
}

/* 6. 市民还车（可更新停放点位） */
void returnBike(BikeSystem *sys)
{
    int id, np;
    printf("\n--- 市民还车 ---\n");
    if (!readInt("请输入归还的车辆 ID（q 取消）：", 1, 999999999, &id)) return;
    int pos = hashFind(sys, id);
    if (pos == -1) { printf("  [失败] 车辆 %d 不存在。\n", id); return; }
    if (sys->table[pos].status != RENTED) {
        printf("  [提示] 车辆 %d 当前并非租借状态。\n", id); return;
    }
    if (!readInt("请输入归还停放点位编号：", 0, POINT_NUM - 1, &np)) return;

    int old = sys->table[pos].point;
    if (np != old) {                   /* 跨点位归还，迁移链表 */
        listRemove(sys, old, id);
        listPushBack(sys, np, id);
        sys->table[pos].point = np;
    }
    sys->table[pos].status = IDLE;
    printf("  [成功] 车辆 %d 已归还至点位 %d，状态恢复为空闲。\n", id, np);
}
