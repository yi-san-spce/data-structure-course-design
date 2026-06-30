/*============================================================================
 *  bike.c —— 结构体模块的底层实现
 *  ---------------------------------------------------------------------------
 *  实现 bike.h 中声明的：输入工具、哈希表（线性探测）、点位双向链表，
 *  以及系统初始化 / 释放 / 演示数据载入。这些是上层各功能模块的基石。
 *==========================================================================*/

#include <stdio.h>
#include <stdlib.h>
#include "bike.h"

/* 车辆状态中文名（下标对应 enum BikeStatus） */
const char *STATUS_NAME[] = { "空闲", "租借", "故障下架" };

/*========================================================================
 *  模块一：输入工具（输入容错）
 *======================================================================*/

/* 读取一个整数，带范围校验与非法字符过滤；成功返回 1，输入 q/Q 取消返回 0 */
int readInt(const char *prompt, int low, int high, int *out)
{
    char buf[64];
    while (1) {
        printf("%s", prompt);
        if (fgets(buf, sizeof(buf), stdin) == NULL) return 0;
        /* 允许输入 q 取消当前操作 */
        if (buf[0] == 'q' || buf[0] == 'Q') return 0;
        char *end;
        long v = strtol(buf, &end, 10);
        /* end==buf 说明没读到数字；跳过空白后须为结束符 */
        if (end == buf) { printf("  [提示] 请输入数字（或 q 取消）。\n"); continue; }
        while (*end == ' ' || *end == '\t' || *end == '\n' || *end == '\r') end++;
        if (*end != '\0') { printf("  [提示] 含非法字符，请重新输入。\n"); continue; }
        if (v < low || v > high) {
            printf("  [提示] 请输入 %d ~ %d 之间的整数。\n", low, high);
            continue;
        }
        *out = (int)v;
        return 1;
    }
}

/*========================================================================
 *  模块二：哈希表操作（线性探测解决冲突）
 *======================================================================*/

/* 散列函数：以车辆 ID 对表长取模 */
int hashFunc(int id) { return id % HASH_SIZE; }

/* 查找车辆 ID 所在槽位下标；找到返回下标，未找到返回 -1。
 * 线性探测：自散列地址起逐格比对，遇 EMPTY 槽即可判定不存在。 */
int hashFind(BikeSystem *sys, int id)
{
    int h = hashFunc(id);
    for (int i = 0; i < HASH_SIZE; i++) {
        int pos = (h + i) % HASH_SIZE;
        if (sys->table[pos].slot == EMPTY) return -1;       /* 探测链终止 */
        if (sys->table[pos].slot == USED && sys->table[pos].id == id)
            return pos;
        /* DELETED 槽继续向后探测 */
    }
    return -1;
}

/* 插入一辆车到哈希表；成功返回槽位下标，表满返回 -1。
 * 冲突时线性探测下一空槽，可复用 DELETED 槽。 */
int hashInsert(BikeSystem *sys, int id, int point, int status)
{
    int h = hashFunc(id);
    for (int i = 0; i < HASH_SIZE; i++) {
        int pos = (h + i) % HASH_SIZE;
        if (sys->table[pos].slot != USED) {   /* EMPTY 或 DELETED 均可存 */
            sys->table[pos].id = id;
            sys->table[pos].point = point;
            sys->table[pos].status = status;
            sys->table[pos].slot = USED;
            return pos;
        }
    }
    return -1;   /* 哈希表已满 */
}

/* 惰性删除：将槽位标记为 DELETED，保证探测链不断裂 */
void hashDelete(BikeSystem *sys, int pos)
{
    if (pos >= 0 && pos < HASH_SIZE && sys->table[pos].slot == USED)
        sys->table[pos].slot = DELETED;
}

/* 装填因子：已用槽位数 / 表容量 */
double loadFactor(BikeSystem *sys)
{
    int used = 0;
    for (int i = 0; i < HASH_SIZE; i++)
        if (sys->table[i].slot == USED) used++;
    return (double)used / HASH_SIZE;
}

/*========================================================================
 *  模块三：点位双向链表操作
 *======================================================================*/

/* 尾插：把车辆结点加入指定点位的双向链表 */
void listPushBack(BikeSystem *sys, int point, int bikeId)
{
    PointNode *node = (PointNode *)malloc(sizeof(PointNode));
    if (node == NULL) { printf("  [错误] 内存分配失败。\n"); return; }
    node->bikeId = bikeId;
    node->prev = NULL;
    node->next = NULL;

    PointNode *head = sys->pointHead[point];
    if (head == NULL) {                 /* 空链表，直接作头结点 */
        sys->pointHead[point] = node;
        return;
    }
    PointNode *p = head;
    while (p->next != NULL) p = p->next; /* 找到尾结点 */
    p->next = node;
    node->prev = p;
}

/* 从指定点位链表中摘除车辆结点（O(1) 调整前驱/后继指针） */
void listRemove(BikeSystem *sys, int point, int bikeId)
{
    PointNode *p = sys->pointHead[point];
    while (p != NULL && p->bikeId != bikeId) p = p->next;
    if (p == NULL) return;              /* 未找到 */

    if (p->prev != NULL) p->prev->next = p->next;
    else sys->pointHead[point] = p->next;   /* 删除的是头结点 */
    if (p->next != NULL) p->next->prev = p->prev;
    free(p);
}

/* 统计指定点位的车辆数（遍历链表） */
int listCount(BikeSystem *sys, int point)
{
    int cnt = 0;
    for (PointNode *p = sys->pointHead[point]; p != NULL; p = p->next) cnt++;
    return cnt;
}

/*========================================================================
 *  系统初始化 / 释放 / 演示数据
 *======================================================================*/

/* 初始化系统：清空哈希表与各点位链表头 */
void initSystem(BikeSystem *sys)
{
    for (int i = 0; i < HASH_SIZE; i++) sys->table[i].slot = EMPTY;
    for (int i = 0; i < POINT_NUM; i++) sys->pointHead[i] = NULL;
    sys->bikeCount = 0;
}

/* 释放所有点位链表结点（程序退出前调用） */
void freeSystem(BikeSystem *sys)
{
    for (int i = 0; i < POINT_NUM; i++) {
        PointNode *p = sys->pointHead[i];
        while (p != NULL) { PointNode *nx = p->next; free(p); p = nx; }
        sys->pointHead[i] = NULL;
    }
}

/* 载入内置演示数据（覆盖多点位、多状态，便于演示与测试） */
void loadDemoData(BikeSystem *sys)
{
    /* {车辆ID, 点位, 状态} */
    int demo[][3] = {
        {1001, 3, IDLE},  {1012, 3, RENTED}, {1023, 3, IDLE},
        {1004, 3, BROKEN},{1005, 5, IDLE},   {1029, 5, IDLE},
        {1018, 5, RENTED},{1010, 5, IDLE},   {1037, 5, IDLE},
        {1042, 5, IDLE},  {1055, 5, IDLE},   {1061, 5, RENTED},
        {1007, 7, IDLE},  {1099, 7, BROKEN}, {1102, 7, IDLE},
        {1110, 12, IDLE}, {1125, 12, RENTED},{1140, 18, IDLE},
    };
    int n = sizeof(demo) / sizeof(demo[0]);
    int added = 0;
    for (int i = 0; i < n; i++) {
        if (hashFind(sys, demo[i][0]) != -1) continue;  /* 已存在则跳过 */
        if (hashInsert(sys, demo[i][0], demo[i][1], demo[i][2]) == -1) break;
        listPushBack(sys, demo[i][1], demo[i][0]);
        sys->bikeCount++;
        added++;
    }
    printf("  [成功] 已载入 %d 辆演示单车（覆盖点位 3/5/7/12/18）。\n", added);
}
