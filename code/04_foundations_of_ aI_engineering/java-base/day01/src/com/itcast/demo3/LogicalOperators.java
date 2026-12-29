package com.itcast.demo3;
/*
    java中的逻辑运算符，展示使用
    & | && ||  !
**/
public class LogicalOperators {
    public static void main(String[] args) {
        int a = 5;
        int b = 10;
        System.out.println(a > b && a < b);
        System.out.println(a < b || a > b);
        System.out.println(a > b & a < b);
        System.out.println(a < b | a > b);
        System.out.println(!(a > b));
    }
}
