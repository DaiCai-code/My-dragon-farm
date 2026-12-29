package com.itdai.set;

import java.util.HashSet;

public class Demo02 {

    public static void main(String[] args) {

        //每一个对象都有对应的哈希值，使用hashcode方法计算得来： 通过计算该对象在堆内存中的地址
        //去重原理：
        //第一步： 存储元素到集合中时，首先会获取当前元素的哈希值，和集合中已有元素的哈希值比较
        //         如果集合中已有元素的哈希值和该元素都不相同，存储该元素到该集合中（不去重）
        //第二步： 如果集合中已有元素的哈希值 和 该元素的哈希值相同，会再次调用equals方法比较结果
        //        如果equals比较之后，结果为false，直接存储该元素
        //        如果equals比较之后，结果为true, 不存储该元素（去重）
        HashSet<Person> hs = new HashSet<>();
        hs.add(new Person("张三",23));
        hs.add(new Person("张三",23));
        hs.add(new Person("李四",24));
        hs.add(new Person("王五",25));
        System.out.println(hs);


    }
}
