package com.itdai.final1;

public class MathUtil {

    //使用 public static final修饰的变量：称为常量
    //可以被类名直接访问， 值不能被更改，权限为public
    //常量的命名规范： 全大写,字母之间使用下划线分隔
    //常量的使用场景:
    //    当某一个值经常使用,而且这个值不变的,可以将该值定义到常量中,以后想要使用该值,只需要使用常量名即可
    public static final double PI = 3.1415926;


    public static final int MAX_VALUE = 2147483647;
    public static final int MIN_VALUE = -2147483648;


    private MathUtil(){}
    public static int getSum(int a,int b){
        return a + b;
    }

    public static int getSum(int a,int b,int c){
        return a + b + c;
    }

    public static double getArea(double r){
        return PI * r * r;
    }

    public static double getPerimeter(double r){
        return PI * r * 2;
    }
}
