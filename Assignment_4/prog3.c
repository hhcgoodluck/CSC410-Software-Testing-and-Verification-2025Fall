//@ ltl invariant noSolution: <> AP(safe != 1) || [] AP(done != 1);

#include <stdio.h>

extern void __VERIFIER_assume(int);
extern int __VERIFIER_nondet_int();

// 0 = left bank, 1 = right bank
int farmer = 0, fox = 0, goose = 0, beans = 0;

int safe = 1;
int done = 0;

int main()
{
    int choice;
    while (1)
    {
        __VERIFIER_assume(farmer == 0 || farmer == 1);
        __VERIFIER_assume(fox == 0 || fox == 1);
        __VERIFIER_assume(goose == 0 || goose == 1);
        __VERIFIER_assume(beans == 0 || beans == 1);

        choice = __VERIFIER_nondet_int(); // 0=none,1=fox,2=goose,3=beans
        __VERIFIER_assume(choice == 0 || choice == 1 || choice == 2 || choice == 3);

        if (choice == 1 && fox == farmer)
            choice = 1;
        else if (choice == 2 && goose == farmer)
            choice = 2;
        else if (choice == 3 && beans == farmer)
            choice = 3;
        else
            choice = 0;

        farmer = 1 - farmer;

        if (choice == 1)
            fox = 1 - fox;
        else if (choice == 2)
            goose = 1 - goose;
        else if (choice == 3)
            beans = 1 - beans;

        if ((fox == goose && fox != farmer) || (goose == beans && goose != farmer))
        {
            safe = 0;
        }

        if (farmer == 1 && fox == 1 && goose == 1 && beans == 1)
        {
            done = 1;
            break;
        }
    }
}