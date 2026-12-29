package com.itdai.homework;

import java.util.ArrayList;

public class work1 {
    public static void main(String[] args) {
        ArrayList<String> list = new ArrayList<>();
        list.add("apple");
        list.add("banana");
        list.add("orange");
        list.add("grape");

        list.set(1, "watermelon");
        list.remove(0);

        System.out.println(list);

        boolean orange = list.contains("orange");
        System.out.println("list contains orange: " + orange);

        System.out.println("list size: " + list.size());
    }
}
