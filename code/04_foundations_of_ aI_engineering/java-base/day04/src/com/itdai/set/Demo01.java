package com.itdai.set;

import java.util.HashSet;

public class Demo01 {
    public static void main(String[] args) {

        //使用set集合存储多个人的姓名
        //Set set = new Set();

        //特点： 无序  元素唯一   元素没有索引
        HashSet<String> hs = new HashSet<>();
        hs.add("张三");
        hs.add("张三");
        hs.add("李四");
        hs.add("王五");
        System.out.println(hs);

    }
}
