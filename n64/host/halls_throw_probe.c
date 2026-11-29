#include "../engine/throw_queue.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static bool verify(const uint8_t *data, int bytes) {
    if (bytes<=8 || (bytes-8)%14 || memcmp(data,"MR64TQ01",8)) return false;
    throw_queue_t queue={0};
    unsigned released=0;
    for (int offset=8;offset<bytes;offset+=14) {
        const uint8_t *row=data+offset;
        if (row[0]>5) return false;
        for (unsigned i=0;i<row[0];++i)
            if (!throw_queue_push(&queue,row[1+i])) return false;
        if (row[6]!=255) {
            if (throw_queue_release(&queue)!=row[6]) return false;
            ++released;
        }
        if (queue.read!=row[7] || queue.write!=row[8]) return false;
        unsigned count=0;
        for (unsigned i=queue.read;i!=queue.write;i=(i+1)%THROW_QUEUE_SLOTS)
            if (row[9+count++]!=queue.request[i]) return false;
        while (count<5) if (row[9+count++]!=255) return false;
    }
    printf("MR64 Halls throw states=%d releases=%u\n",(bytes-8)/14,released);
    return released!=0;
}

static bool verify_limits(void) {
    throw_queue_t q={0};
    if (throw_queue_release(&q)!=-1 || throw_queue_push(&q,3)) return false;
    for (unsigned i=0;i<5;++i) if (!throw_queue_push(&q,i%3)) return false;
    if (throw_queue_push(&q,2)) return false;
    for (unsigned i=0;i<5;++i) if (throw_queue_release(&q)!=(int)(i%3)) return false;
    return throw_queue_front(&q)==-1;
}

#ifndef MR64_HALLS_THROWS_EMBEDDED
int main(int argc,char **argv) {
    if (argc!=3 || !verify_limits()) return 1;
    for (int i=1;i<argc;++i) {
        FILE *fp=fopen(argv[i],"rb");
        if (!fp || fseek(fp,0,SEEK_END)) return 1;
        const long length=ftell(fp);
        if (length<8 || length>4000000 || fseek(fp,0,SEEK_SET)) return 1;
        uint8_t *data=malloc(length);
        if (!data || fread(data,1,length,fp)!=(size_t)length || !verify(data,length)) return 1;
        fclose(fp);free(data);
    }
    return 0;
}
#endif
