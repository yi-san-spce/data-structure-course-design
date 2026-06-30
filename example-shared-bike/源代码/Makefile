# ============================================================================
#  Makefile —— 共享单车城市运维调度系统
#  ---------------------------------------------------------------------------
#  用法：
#    make          编译生成可执行文件 bike（Windows 下为 bike.exe）
#    make run      编译并运行
#    make clean    清理可执行文件与数据文件
# ============================================================================

CC      = gcc
CFLAGS  = -Wall -Wextra -std=c11
TARGET  = bike
OBJS    = main.o bike.o operations.o rental.o analysis.o filter.o fileio.o

# 默认目标：链接生成可执行文件
$(TARGET): $(OBJS)
	$(CC) $(CFLAGS) -o $(TARGET) $(OBJS)

# 各目标文件依赖（头文件改动后自动重编）
main.o:       main.c bike.h operations.h rental.h analysis.h filter.h fileio.h
bike.o:       bike.c bike.h
operations.o: operations.c operations.h bike.h
rental.o:     rental.c rental.h bike.h
analysis.o:   analysis.c analysis.h bike.h
filter.o:     filter.c filter.h bike.h
fileio.o:     fileio.c fileio.h bike.h

%.o: %.c
	$(CC) $(CFLAGS) -c $< -o $@

.PHONY: run clean
run: $(TARGET)
	./$(TARGET)

clean:
	-rm -f $(OBJS) $(TARGET) $(TARGET).exe bike_data.txt
