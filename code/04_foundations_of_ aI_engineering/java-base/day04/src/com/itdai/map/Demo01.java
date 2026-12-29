package com.itdai.map;

import java.util.HashMap;

public class Demo01 {
    public static void main(String[] args) {

        //定义一个双列集合，存储多个人的姓名和对应的成绩
        //特点：
        //  1、双列集合存储元素，无序
        //  2、双列集合的key唯一
        //  3、双列集合的value可以重复
        HashMap<String,Double> hm = new HashMap<>();
        hm.put("张三",99.8);
        hm.put("李四",89.8);
        hm.put("王五",69.8);
        hm.put("赵六",79.8);
        System.out.println(hm);

        hm.put("张三",100.0);
        System.out.println(hm);
        hm.put("周七",100.0);
        System.out.println(hm);

    }
}
