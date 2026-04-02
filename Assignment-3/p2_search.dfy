// CSC410 Assignment 3: Problem 2

// Problem 2:
// A simple recursive search algorithm that searches for a key in an array
// The entry method search( ) has already been annotated with the necessary postconditions
// Add the missing annotations to search aux( ) to prove the correctness of the whole algorithm

method search(a : array<int>, key : int) returns (idx : int)
    ensures 0 <= idx ==> idx < a.Length && a[idx] == key
    ensures idx < 0 ==> forall k :: 0 <= k < a.Length ==> a[k] != key // <-- verify this by verifying search_aux
{
    if (a.Length == 0){
        return -1;
    }

    idx := search_aux(a,key,0);
    return idx;
}

method search_aux(a : array<int>, key : int, i : int) returns (idx : int)
    // <-- add things here to solve Problem 2
    requires 0 <= i < a.Length
    ensures 0 <= idx ==> idx < a.Length && a[idx] == key
    ensures idx < 0 ==> forall k :: i <= k < a.Length ==> a[k] != key
    decreases a.Length - i
{
    if (a[i] == key){
        return i;
    }

    if (i == a.Length -1){
        return -1;
    }
    idx := search_aux(a,key,i+1);
    return idx;
}
