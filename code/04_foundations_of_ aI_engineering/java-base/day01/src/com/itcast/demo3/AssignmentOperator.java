package com.itcast.demo3;
/*
    java中的 赋值运算符，展示使用
    =, +=, -=, *=, /=, %=, 。。。。。
    +=:加赋值
    -=:减赋值
    *=:乘赋值
    /=:除赋值
    。。。。。。。。
    内含强制类型转换
* */


public class AssignmentOperator {
    public static void main(String[] args) {
        int a = 10;
        int b = 20;
        byte c = 5;
        byte d = 3;
//        System.out.println(a += b); // a = a + b
//        System.out.println(a -= b); // a = a - b
//        System.out.println(a *= b); // a = a * b
//        System.out.println(a /= b); // a = a / b
//        System.out.println(a %= b); // a = a % b
        System.out.println(c += a); // c = c + d
        System.out.println(d -= b); // c = c - d
        System.out.println(c *= d);

    }
}
