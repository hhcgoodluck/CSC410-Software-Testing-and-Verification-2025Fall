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

function count(a : seq<int>, v : nat) : nat 
{
  if |a| > 0 then 
    if a[0] == v then 1 + count(a[1..],v)
    else count(a[1..], v)
  else 0 
}


ghost predicate is_permutation(a : seq<int>, b : seq<int>) 
{
  forall v :: count(a,v) == count(b,v)
}

lemma count_distrib(a : seq<int>, b : seq<int>)
  ensures forall v :: count(a+b,v) == count(a,v) + count(b,v)
{
    forall (v:nat) 
     ensures count(a+b,v) == count(a,v) + count(b,v)
    {
        if (a==[]) {
            calc {
                count(a + b,v);
                ==
                {assert a+b==b;}
                count(b,v);
                ==
                0 + count(b,v);
                ==
                {assert count(a,v) == 0;}
                count(a,v) + count(b,v);
            }
        }
        else { // a = [x,..]
            var x := a[0];
            calc {
                count(a+b,v);
                ==
                {assert a + b == [x] + (a[1..] + b);}
                count([x] + (a[1..] + b), v); 
                == 
                if x == v then 1 + count(a[1..] + b,v) else count(a[1..] + b,v);
                ==
                if x == v then 1 + count(a[1..],v) + count(b,v) else count(a[1..],v) + count(b,v);
            }
        }
    }

}

lemma count_distrib_3(a : seq<int>, b : seq<int>, c : seq<int>)
  ensures forall v :: count(a+b+c,v) == count(a,v) + count(b,v) + count(c,v)
{
  count_distrib(a,b);
  count_distrib(a+b,c);
}


method BubbleSort(a: array<int>)
  modifies a
  ensures sorted(a, 0, a.Length-1)
  ensures is_permutation(a[..], old(a[..]))
  {
    var i := a.Length - 1;
    while(i > 0)
      invariant i < 0 ==> a.Length == 0 
      invariant sorted(a, i, a.Length-1)
      invariant partitioned(a, i)
      invariant is_permutation(a[..], old(a[..]))
      {
        var j := 0;
        while (j < i)
          invariant 0 < i < a.Length && 0 <= j <= i
          invariant sorted(a, i, a.Length-1)
          invariant partitioned(a, i)
          invariant forall k :: 0 <= k <= j ==> a[k] <= a[j]
          invariant is_permutation(a[..], old(a[..]))
          {
            if(a[j] > a[j+1])
              {
                ghost var s := a[..];
                a[j], a[j+1] := a[j+1], a[j];
                ghost var v1, v2 := s[j+1], s[j];
                assert a[..] == a[..j] + [v1,v2] + a[j+2..];
                assert     s == a[..j] + [v2,v1] + a[j+2..];
                count_distrib_3(a[..j] , [v1,v2] , a[j +2..]);
                count_distrib_3(a [..j] ,[v2,v1] , a[j +2..]) ;
                assert forall v :: count (a [..] , v) == count(a[..j],v) + count([v1,v2],v) + count(a[j+2..],v);
                assert is_permutation([v1,v2], [v2,v1]);
                assert is_permutation(a[..],s[..]);
              }
              j := j + 1;
          }
          i := i -1;
      }
  }
