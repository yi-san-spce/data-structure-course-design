/*============================================================================
 *  bike.h —— 结构体模块（数据结构定义 + 底层操作声明）
 *  ---------------------------------------------------------------------------
 *  共享单车城市运维调度系统 · 数据结构与算法课程设计（选题9）
 *
 *  本头文件集中定义系统的全部数据结构与常量，并声明两大核心数据结构
 *  （哈希表 / 双向链表）的底层操作，供各功能模块包含使用：
 *    1. 哈希表（线性探测解决冲突）—— 以车辆 ID 为关键字，O(1) 检索单车
 *    2. 双向链表（每个停放点位一条）—— 管理该点位当前停放的车辆集合
 *==========================================================================*/

#ifndef BIKE_H
#define BIKE_H

/*--------------------------- 常量与状态定义 -------------------------------*/
#define HASH_SIZE 101          /* 哈希表容量，取素数以减少聚集冲突        */
#define POINT_NUM 20           /* 城市停放点位总数（编号 0 ~ POINT_NUM-1）*/
#define FULL_LINE 8            /* 点位"爆满"阈值：车辆数达到该值即视为爆满*/
#define DATA_FILE "bike_data.txt"   /* 数据持久化文件名                   */

/* 槽位占用状态 */
enum SlotState { EMPTY = 0, USED = 1, DELETED = 2 };

/* 车辆使用状态 */
enum BikeStatus { IDLE = 0, RENTED = 1, BROKEN = 2 };

/* 车辆状态中文名（下标对应 enum BikeStatus），定义见 bike.c */
extern const char *STATUS_NAME[];

/*----------------------------- 数据结构 -----------------------------------*/

/* 点位双向链表结点：记录停在该点位的一辆车的 ID */
typedef struct PointNode {
    int               bikeId;   /* 车辆 ID                    */
    struct PointNode *prev;     /* 前驱指针                   */
    struct PointNode *next;     /* 后继指针                   */
} PointNode;

/* 哈希表槽位：存储一辆单车的完整信息 */
typedef struct {
    int id;        /* 车辆 ID（关键字）                       */
    int point;     /* 当前停放点位编号                        */
    int status;    /* 车辆状态，见 enum BikeStatus            */
    int slot;      /* 槽位状态，见 enum SlotState             */
} HashSlot;

/* 系统主结构：哈希表 + 各点位链表头。通过指针传参，避免全局变量 */
typedef struct {
    HashSlot   table[HASH_SIZE];       /* 哈希表数组              */
    PointNode *pointHead[POINT_NUM];   /* 每个点位一条双向链表头  */
    int        bikeCount;              /* 当前在册单车总数        */
} BikeSystem;

/*----------------------------- 函数声明 -----------------------------------*/


/*------------------------- 模块一：输入工具 -------------------------------*/
/* 读取一个整数，带范围校验与非法字符过滤；成功返回 1，输入 q/Q 取消返回 0 */
int readInt(const char *prompt, int low, int high, int *out);

/*--------------- 模块二：哈希表操作（线性探测解决冲突）-------------------*/
int    hashFunc(int id);                                  /* 散列函数      */
int    hashFind(BikeSystem *sys, int id);                 /* 查找槽位下标  */
int    hashInsert(BikeSystem *sys, int id, int point, int status); /* 插入  */
void   hashDelete(BikeSystem *sys, int pos);              /* 惰性删除      */
double loadFactor(BikeSystem *sys);                       /* 装填因子      */

/*------------------- 模块三：点位双向链表操作 -----------------------------*/
void listPushBack(BikeSystem *sys, int point, int bikeId);/* 尾插          */
void listRemove(BikeSystem *sys, int point, int bikeId);  /* 摘除结点      */
int  listCount(BikeSystem *sys, int point);               /* 统计车辆数    */

/*------------------- 系统初始化 / 释放 / 演示数据 -------------------------*/
void initSystem(BikeSystem *sys);    /* 初始化：清空哈希表与各点位链表头  */
void freeSystem(BikeSystem *sys);    /* 释放所有点位链表结点              */
void loadDemoData(BikeSystem *sys);  /* 载入内置演示数据                  */

#endif /* BIKE_H */
