CC ?= gcc
CFLAGS := -m32 -O0 -fno-stack-protector -fno-pie -no-pie

all: target
target: target.c
	$(CC) $(CFLAGS) -o $@ $<
clean:
	rm -f target