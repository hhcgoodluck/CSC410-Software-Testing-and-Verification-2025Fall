// Bubble Sort 冒泡排序算法
// Dafny implementation of Bubble Sort
// asserts that a[l..u] is sorted
predicate sorted(a: array<int>, l: int, u: int)
  reads a
  {
    forall i, j :: 0 <= l <= i <= j <= u < a.Length ==> a[i] <= a[j]
  }

// asserts that every element before index i is <= every element after index i 
predicate partitioned(a: array<int>, i: int)
  reads a
  {
    forall k, k' :: 0 <= k <= i < k' < a.Length ==> a[k] <= a[k']
  }

method BubbleSort(a: array<int>)
  modifies a
  ensures sorted(a, 0, a.Length-1)
  {
    var i := a.Length - 1;
    while(i > 0)
      {
        var j := 0;
        while (j < i)
          {
            if(a[j] > a[j+1])
              {
                a[j], a[j+1] := a[j+1], a[j];
              }
              j := j + 1;
          }
          i := i -1;
      }
  }