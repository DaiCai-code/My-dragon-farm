package com.itdai.array;

public class Demo01 {
    public static void main(String[] args) {

        //数组的特点:
        // 1. 数组中存储的元素类型必须相同
        // 2. 数组的容量是固定的

        //第一中定义方式:静态初始化数组
        //简写格式:  数据类型[] 数组名 = {元素1,元素2....}
        int[] arr1 = {10,20,30,40,50,10,10};

        //静态初始化数组 完全体格式:
        //数据类型[] 数组名 = new 数据类型[]{元素1,元素2....}
        double[] arr2 = new double[]{1.1,1.2,1.3};
        //完全体格式,可以将数组的定义和赋值分开实现
        double[] arr3;
        arr3 = new double[]{1.1,2.2,3.3};


        //第二种定义数组方式: 动态初始化数组
        //数据类型[] 数组名 = new 数据类型[数组的容量]
        String[] strs = new String[3];
    }
}
