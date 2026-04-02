// Fibonacci Sequence 斐波那契数列算法
// Dafny implementation of Fibonacci numbers
// evaluate the n'th fibonnaci number (2^n)

// Recursive definition of Fibonacci numbers
function fib(n : nat) : nat
{
  if n < 2 then n else fib(n-1) + fib(n-2)
}

// Iterative implementation of Fibonacci numbers
method fib_iterative(n : nat) returns (x:nat)
  ensures x == fib(n)
{
  x := 0;
  var i := 0;
  var y := 1;
  var tmp;

  while i < n
    invariant n >= i >= 0
    invariant x == fib(i)
    invariant y == fib(i+1)
  {
    tmp := x;
    x := y;
    y := tmp + y;
    i := i+1;
  }
}