package com.itdai.homework;

import java.util.ArrayList;
import java.util.Iterator;

public class work3 {
    public static void main(String[] args) {
        ArrayList<String> list = new ArrayList<>();
        list.add("华为手机");
        list.add("小米手机");
        list.add("华为平板");
        list.add("苹果手机");
        list.add("华为手表");

        Iterator<String> iterator = list.iterator();
        while (iterator.hasNext()) {
            String item = iterator.next();
            if (item.contains("华为")){
                iterator.remove();
            }
        }
        System.out.println(list);
    }
}
