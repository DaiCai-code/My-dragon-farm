package com.itcast.method;

public class MethodParamDemo {
    public static void main(String[] args) {
        addMethod(10, 20);
        addMethod(10, 30);
        addMethod(10, 40);
        addMethod(10, 20, 30);
        addMethod(10, 20, 30, 40);
    }
    public static void addMethod(int a, int b) {
        System.out.println(a + b);
    }
    public static void addMethod(int a, int b, int c) {
        System.out.println(a + b + c);
    }
    public static void addMethod(int a, int b, int c, int d) {
        System.out.println(a + b + c + d);
    }
}
