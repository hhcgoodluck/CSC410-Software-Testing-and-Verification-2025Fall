# Python 标准库自带的单元测试框架 unittest
import unittest

# 第三方框架 基于 unittest 更简洁强大
# import pytest

def myFunction(x:int): 
    return x*x

def myFunction_fault(x:int):
    return x*x if x >= 0 else 0 

class TestMyFunction(unittest.TestCase):

    def test_1(self):
        self.assertEqual(myFunction(10),100)

    def test_2(self):
        self.assertEqual(myFunction(-2),4)
    
    def test_3(self):
        self.assertEqual(myFunction(0),0)


class TestMyBadFunction(unittest.TestCase):
    def test_1_copy(self):
        self.assertEqual(myFunction_fault(10),100)

    def test_2_copy(self):
        self.assertEqual(myFunction_fault(-2),4)
    
    def test_3_copy(self):
        self.assertEqual(myFunction_fault(0),0)

if __name__ == "__main__":
    unittest.main()