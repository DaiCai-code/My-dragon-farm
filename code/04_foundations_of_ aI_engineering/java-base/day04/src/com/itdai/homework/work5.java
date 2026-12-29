package com.itdai.homework;

import java.util.HashMap;

public class work5 {
    public static void main(String[] args) {
        String[] data = {"语文-90","数学-95","英语-88"};
        HashMap<String, Integer> map = new HashMap<>();

        for (String s : data) {
            String[] split = s.split("-");
            map.put(split[0], Integer.parseInt(split[1]));
        }

        System.out.println(map);
    }
}
