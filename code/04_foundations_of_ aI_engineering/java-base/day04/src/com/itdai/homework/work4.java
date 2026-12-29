package com.itdai.homework;

import java.util.HashMap;
import java.util.HashSet;

public class work4 {
    public static void main(String[] args) {
        HashSet<Person> set = new HashSet<>();
        set.add(new Person("张三", 18));
        set.add(new Person("张三", 18));
        set.add(new Person("李四", 24));
        System.out.println(set);
    }
}
