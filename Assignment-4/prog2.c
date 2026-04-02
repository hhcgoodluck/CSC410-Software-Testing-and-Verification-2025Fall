//@ ltl invariant tempHitsTInfOften: [] <> AP(t == T);

#include <stdio.h>

extern void __VERIFIER_assume(int);
extern int __VERIFIER_nondet_int();


int t,T=10;

int main(){
    int b;
    t= __VERIFIER_nondet_int();

    while (1) {  

    if (t < T) {
        while (t < T) {   
            t = t + 1;
        }
    } else if (t > T) {
        while (t > T) {   
            t = t - 1;       
        }
    }
    
    b = __VERIFIER_nondet_int();
    if(b){
        t = t + 1;
    } else{
        t = t-1;
    }
}
}