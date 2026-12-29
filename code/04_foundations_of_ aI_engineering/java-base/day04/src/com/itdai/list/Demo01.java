package com.itdai.list;

import java.util.ArrayList;

public class Demo01 {

    public static void main(String[] args) {

        //使用List集合，存储多个人的姓名
        //List list = new List();

        //特点：
        //   1、定义集合时，指定集合存储元素的类型，如果不指定，默认使用Object类型对象存储
        //   2、指定集合的类型后，该集合中只能存储该类型的数据
        //   3、List集合是有序、可以重复、有索引
        ArrayList<String> list1 = new ArrayList<>();
        list1.add("张三");
        list1.add("李四");
        list1.add("张三");
        list1.add("王五");
        System.out.println(list1);

        ArrayList<Integer> list2 = new ArrayList<>();
        list2.add(100);//自动装箱
        list2.add(100);//自动装箱
        list2.add(200);//自动装箱
        System.out.println(list2);
    }
}
