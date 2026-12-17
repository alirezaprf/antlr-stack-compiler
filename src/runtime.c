/* GNU C target for the integer subset. The two stacks share one array. */
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>

enum { CAPACITY = 4096 };
union cell { int i; void *l; };
static union cell m[CAPACITY];
static int top, base, bottom = CAPACITY;

static void fail(const char *message) {
    fprintf(stderr, "%s\n", message);
    exit(2);
}

static void reserve(int n) {
    if (bottom - top < n) fail("stack capacity exceeded");
}

static void push(int value) {
    reserve(1);
    m[top++].i = value;
}

static int checked(long long value) {
    if (value > INT_MAX || value < INT_MIN) fail("integer overflow");
    return (int)value;
}

#ifdef TRACE
static void trace(const char *event) {
    fprintf(stderr, "%-18s base=%d top=%d bottom=%d  [", event, base, top, bottom);
    for (int i = 0; i < top; ++i)
        fprintf(stderr, "%s%d", i ? ", " : "", m[i].i);
    fputs("]\n", stderr);
}
#else
#define trace(event) ((void)0)
#endif

int main(void) {
    /* GENERATED */
    return 0;
}
