//@ ltl invariant eventuallyBGreaterA: <> AP(b > a);

#include <stdio.h>

extern void __VERIFIER_assume(int);
extern int __VERIFIER_nondet_int();

int a, b;

int main()
{
    a = __VERIFIER_nondet_int();
    b = __VERIFIER_nondet_int();

    __VERIFIER_assume(a <= b + 39);

    for (int i = 0; i < 10; i++)
    {
        a++;
        for (int j = 0; j < 5; j++)
        {
            if (a % 2 == 1)
            {
                b = b + 2;
            }
        }
    }
}