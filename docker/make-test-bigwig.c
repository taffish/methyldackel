/* Synthetic packaging fixture, not a biological mappability resource. */
#include <bigWig.h>
#include <stdint.h>
#include <stdio.h>
int main(int argc, char **argv) {
    const char *chroms[] = {"chrCG"};
    uint32_t sizes[] = {100}, start[] = {0}, end[] = {100};
    float values[] = {1.0f};
    if(argc != 2 || bwInit(128 * 1024)) return 1;
    bigWigFile_t *fp = bwOpen(argv[1], NULL, "w");
    if(!fp || bwCreateHdr(fp, 0)) return 2;
    fp->cl = bwCreateChromList(chroms, sizes, 1);
    if(!fp->cl || bwWriteHdr(fp) || bwAddIntervals(fp, chroms, start, end, values, 1)) return 3;
    bwClose(fp);
    bwCleanup();
    return 0;
}
