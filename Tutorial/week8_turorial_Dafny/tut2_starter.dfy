method BubbleSortUpperBound(a: array<int>) returns (n: nat) 
  modifies a
  ensures n <= (a.Length * (a.Length - 1))/2
{
    var i := a.Length - 1;
    n := 0;
    while (i > 0)
    {
        var j := 0;

        while (j < i)
        {
            if(a[j] > a[j+1]){
                a[j], a[j+1] := a[j+1], a[j];
                n := n + 1;
              }   
              j := j + 1;
          }
          i := i -1;
      }
}


method BubbleSortExactBound(a: array<int>) returns (n: nat) 
  modifies a
  requires forall k , k' :: 0 <= k < k' < a.Length ==> a[k] > a[k']
  ensures n == (a.Length * (a.Length - 1))/2
{
    var i := a.Length - 1;
    n := 0;

    while (i > 0)
    {
        var j := 0;

        while (j < i)
        {
            if(a[j] > a[j+1])
              {
                a[j], a[j+1] := a[j+1], a[j];
                n := n + 1;
              }   
              j := j + 1;
          }
          i := i -1;
      }
}