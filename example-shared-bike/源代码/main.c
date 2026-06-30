/*============================================================================
 *  main.c —— 主程序（菜单交互入口）
 *  ---------------------------------------------------------------------------
 *  共享单车城市运维调度系统 · 数据结构与算法课程设计（选题9）
 *
 *  本系统采用模块化多文件组织，各文件职责：
 *    bike.h / bike.c          —— 数据结构定义 + 哈希表/双向链表底层操作
 *    operations.h / .c        —— ① 运维操作管理（投放/故障下架/调度转移）
 *    rental.h / .c            —— ② 租还车业务（租车/还车）
 *    analysis.h / .c          —— ③ 检索与分析（哈希检索/负载分析快排）
 *    filter.h / .c            —— ④ 数据筛选（故障车/空闲可租车）
 *    fileio.h / .c            —— ⑤ 数据与系统（报表导出/持久化）
 *    main.c                   —— 主菜单与主循环（本文件）
 *
 *  编译：gcc *.c -o bike      （或使用配套 Makefile：make）
 *  说明：纯 C 手写哈希表（线性探测）与双向链表，系统状态封装于 BikeSystem
 *        结构体并通过指针传参，避免使用全局变量。源码统一 UTF-8 编码，
 *        Windows 下在程序启动时切换控制台代码页为 UTF-8，确保中文不乱码。
 *==========================================================================*/

#include <stdio.h>

#ifdef _WIN32
#include <windows.h>      /* SetConsoleOutputCP / SetConsoleCP */
#endif

#include "bike.h"
#include "operations.h"
#include "rental.h"
#include "analysis.h"
#include "filter.h"
#include "fileio.h"

/* 打印主菜单 */
static void printMenu(void)
{
    printf("\n");
    printf("============ 共享单车城市运维调度系统 ============\n");
    printf("  1. 投放新单车         2. 按 ID 哈希检索\n");
    printf("  3. 故障报修下架       4. 跨点位调度转移\n");
    printf("  5. 市民租车           6. 市民还车\n");
    printf("  7. 点位负载分析       8. 数据筛选\n");
    printf("  9. 报表导出文件      10. 载入演示数据\n");
    printf("  0. 退出系统\n");
    printf("==================================================\n");
}

/* 在 Windows 控制台启用 UTF-8 输出，避免中文乱码（其它平台默认即 UTF-8）*/
static void enableUtf8Console(void)
{
#ifdef _WIN32
    SetConsoleOutputCP(65001);
    SetConsoleCP(65001);
#endif
}

int main(void)
{
    enableUtf8Console();

    BikeSystem sys;
    initSystem(&sys);

    /* 启动时尝试从本地文件载入历史数据 */
    int loaded = loadFromFile(&sys);
    if (loaded >= 0)
        printf("[启动] 已从 %s 载入 %d 辆单车的历史数据。\n", DATA_FILE, loaded);
    else
        printf("[启动] 未发现历史数据文件，可选择菜单 10 载入演示数据。\n");

    int op;
    int running = 1;
    while (running) {
        printMenu();
        if (!readInt("请输入功能编号（0~10）：", 0, 10, &op)) {
            /* 输入 q 视作返回菜单 */
            continue;
        }
        switch (op) {
            case 1:  addBike(&sys);       break;
            case 2:  searchBike(&sys);    break;
            case 3:  reportBroken(&sys);  break;
            case 4:  dispatchBike(&sys);  break;
            case 5:  rentBike(&sys);      break;
            case 6:  returnBike(&sys);    break;
            case 7:  analyzeLoad(&sys);   break;
            case 8:  filterBikes(&sys);   break;
            case 9:  exportReport(&sys);  break;
            case 10: loadDemoData(&sys);  break;
            case 0:
                exportReport(&sys);       /* 退出前自动保存 */
                running = 0;
                break;
        }
    }

    freeSystem(&sys);
    printf("\n[退出] 数据已保存，感谢使用，再见！\n");
    return 0;
}
