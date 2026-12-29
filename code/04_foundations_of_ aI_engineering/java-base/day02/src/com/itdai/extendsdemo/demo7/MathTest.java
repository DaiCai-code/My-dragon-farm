package com.itdai.extendsdemo.demo7;

public class MathTest {
    public static void main(String[] args) {
        //求绝对值
        System.out.println(Math.abs(-10));
        System.out.println(Math.abs(10));
        //向上取整
        System.out.println(Math.ceil(10.1));
        System.out.println(Math.ceil(10.9));
        //向下取整
        System.out.println(Math.floor(10.1));
        System.out.println(Math.floor(10.9));
        //求a的b次幂
        System.out.println(Math.pow(2, 3));
        //四舍五入
        System.out.println(Math.round(10.5));
    }
}
