package com.itcast.method;

public class MethodReturnDemo {
    public static void main(String[] args) {
        int result = add(1, 2, 3, 4);
        System.out.println(result);
    }
    public static int add(int a, int b, int c, int d) {
        return a + b + c + d;
    }
}
