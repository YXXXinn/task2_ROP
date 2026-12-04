CC ?= gcc
CFLAGS := -O0 -fno-stack-protector -fno-pie

all: target

target: target.c
	$(CC) $(CFLAGS) -o $@ $<

clean:
	rm -f target