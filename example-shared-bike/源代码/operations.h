/*============================================================================
 *  operations.h —— 功能模块①：运维操作管理
 *  ---------------------------------------------------------------------------
 *  对应参考图功能框「运维操作管理」：投放新单车、故障报修下架、跨点位调度转移。
 *==========================================================================*/

#ifndef OPERATIONS_H
#define OPERATIONS_H

#include "bike.h"

void addBike(BikeSystem *sys);       /* 1. 投放新单车       */
void reportBroken(BikeSystem *sys);  /* 3. 故障报修下架     */
void dispatchBike(BikeSystem *sys);  /* 4. 跨点位调度转移   */

#endif /* OPERATIONS_H */
