package com.itcast.demo3;
/*
    java中的 算术运算符，展示使用
    +, -, *, /, %, ++, --

    /:除法,在java为整除
    %:取余

* */
public class ArithmeticOperators {
    public static void main(String[] args) {
        int a = 78;
        int b = 7;
        int c = ++ a;
        int d = b--;
        System.out.println(a);
        System.out.println(b);
        System.out.println(c);
        System.out.println(d);
        System.out.println(a + b);
        System.out.println(a - b);
        System.out.println(a * b);
        System.out.println(a / b);
        System.out.println(a % b);
        System.out.println(a++);
        System.out.println(--b);
    }
}
