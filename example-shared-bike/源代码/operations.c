/*============================================================================
 *  operations.c —— 功能模块①：运维操作管理 实现
 *  ---------------------------------------------------------------------------
 *  投放新单车（写哈希表 + 挂点位链表）、故障报修下架（改状态退出可用集）、
 *  跨点位调度转移（源链表摘除 + 目标链表挂入 + 同步哈希表点位字段）。
 *==========================================================================*/

#include <stdio.h>
#include "operations.h"

/* 1. 投放新单车 */
void addBike(BikeSystem *sys)
{
    int id, point;
    printf("\n--- 投放新单车 ---\n");
    if (!readInt("请输入车辆 ID（正整数，q 取消）：", 1, 999999999, &id)) return;
    if (hashFind(sys, id) != -1) {
        printf("  [失败] 车辆 ID %d 已存在，请勿重复投放。\n", id);
        return;
    }
    if (!readInt("请输入停放点位编号：", 0, POINT_NUM - 1, &point)) return;

    int pos = hashInsert(sys, id, point, IDLE);
    if (pos == -1) { printf("  [失败] 哈希表已满，无法投放。\n"); return; }
    listPushBack(sys, point, id);
    sys->bikeCount++;
    printf("  [成功] 单车 %d 已投放到点位 %d（状态：空闲）。\n", id, point);
}

/* 3. 故障报修下架 */
void reportBroken(BikeSystem *sys)
{
    int id;
    printf("\n--- 故障报修下架 ---\n");
    if (!readInt("请输入故障车辆 ID（q 取消）：", 1, 999999999, &id)) return;
    int pos = hashFind(sys, id);
    if (pos == -1) { printf("  [失败] 车辆 %d 不存在。\n", id); return; }
    if (sys->table[pos].status == BROKEN) {
        printf("  [提示] 车辆 %d 已是故障下架状态。\n", id); return;
    }
    sys->table[pos].status = BROKEN;
    printf("  [成功] 车辆 %d 已标记为故障下架，退出可用集合。\n", id);
}

/* 4. 跨点位调度转移 */
void dispatchBike(BikeSystem *sys)
{
    int id, dst;
    printf("\n--- 跨点位调度转移 ---\n");
    if (!readInt("请输入要调度的车辆 ID（q 取消）：", 1, 999999999, &id)) return;
    int pos = hashFind(sys, id);
    if (pos == -1) { printf("  [失败] 车辆 %d 不存在。\n", id); return; }
    int src = sys->table[pos].point;
    if (!readInt("请输入目标点位编号：", 0, POINT_NUM - 1, &dst)) return;
    if (dst == src) { printf("  [提示] 目标点位与当前点位相同，无需调度。\n"); return; }

    listRemove(sys, src, id);          /* 从源点位链表摘除      */
    listPushBack(sys, dst, id);        /* 挂入目标点位链表      */
    sys->table[pos].point = dst;       /* 同步更新哈希表点位字段 */
    printf("  [成功] 车辆 %d 已从点位 %d 调度至点位 %d。\n", id, src, dst);
}
