CC ?= gcc
CFLAGS := -O0 -fno-stack-protector -fno-pie

all: target

target: target.c gadgets.c
	$(CC) $(CFLAGS) -o $@ target.c gadgets.c

clean:
	rm -f target