// Binary Search 二分查找算法
// Dafny implementation of Binary Search
// search for `key` within a[low..high] （已排序数组）

method BinarySearch(a: array<int>, low: int, high: int, key: int) returns (index: int)

  // 前置条件 (Precondition)
  requires 0 <= low  &&  high < a.Length
  requires forall j,k:: low <= j < k <= high ==> a[j] <= a[k]

  // 后置条件 (Postconditions)
  ensures (index == -1) || (low <= index <= high) // <-- was missing during in-class demo!
  ensures (low <= index <= high) ==> a[index] == key
  ensures index < low ==> forall k:: low <= k <= high ==> a[k] != key

  // 终止性度量 (Termination Measure)
  decreases high - low

{
  if low > high {
    return -1;
  } else {
    // low <= high
    // high - low >= 0
    var mid: nat := (low + high)/2;
    if a[mid] == key {
      return mid;
    } else if a[mid] < key {
      assert low < mid + 1;
      var r:int := BinarySearch(a, mid + 1, high, key);
      return r;
    } else {
      assert mid - 1 < high;
      var r:int := BinarySearch(a, low, mid - 1, key);
      return r;
    }
  }
}