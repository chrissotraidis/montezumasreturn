// Synthetic scheduling contract, separate from gameplay/audio evidence.
#include "factory_clock.h"
#include <math.h>
#include <stdio.h>
#include <string.h>
static int check(bool yes,const char *what) { if (!yes) fprintf(stderr,"FAIL %s\n",what);return !yes; }
int main(void) {
    factory_clock_t c;
    factory_clock_reset(&c,.25f,1);factory_clock_t before=c;
    int failed=check(factory_clock_tick(&c,.25f,3,10,false)==0 && !memcmp(&c,&before,sizeof c),"OFF freezes timer and RNG");
    failed+=check(factory_clock_tick(&c,.25f,3,.25f,true)==0 && c.attempts==0,"strict zero boundary");
    failed+=check(factory_clock_tick(&c,.25f,3,.001f,true)==1 && c.attempts==1,"first probabilistic attempt");
    failed+=check(factory_clock_tick(&c,.25f,3,1,true)==1 && c.attempts==5 && c.products==2,"catch up every period without jitter");
    before=c;factory_clock_reset(&c,.25f,1);
    factory_clock_tick(&c,.25f,3,.25f,true);factory_clock_tick(&c,.25f,3,.001f,true);factory_clock_tick(&c,.25f,3,1,true);
    failed+=check(!memcmp(&c,&before,sizeof c),"repeatable reset");
    factory_clock_reset(&c,.125f,7);
    failed+=check(factory_clock_tick(&c,.125f,0,1,true)==7 && c.attempts==7 && c.random==7,"zero chance field means always");
    before=c;factory_clock_tick(&c,0,0,.1f,true);factory_clock_tick(&c,.125f,0,NAN,true);
    failed+=check(!memcmp(&c,&before,sizeof c),"invalid steps do not advance");
    printf("{\"passed\":%s,\"synthetic\":true}\n",failed ? "false" : "true");return failed ? 1 : 0;
}
