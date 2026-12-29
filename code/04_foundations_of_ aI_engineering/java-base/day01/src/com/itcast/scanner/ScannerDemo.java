package com.itcast.scanner;

import java.util.Scanner;

public class ScannerDemo {
    public static void main(String[] args) {
        System.out.println("请输入您的年龄：");
        Scanner sc = new Scanner(System.in);
        int age = sc.nextInt();
        System.out.println("请输入您有多少钱：");
        double money = sc.nextDouble();
        System.out.println("请输入您的姓名：");
        String name = sc.next();
        System.out.println("您输入的信息是：");
        System.out.println("姓名：" + name + "，年龄：" + age + "，钱：" + money);
    }
}
