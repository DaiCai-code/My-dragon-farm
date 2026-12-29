package com.itdai.stringbuilder;

public class Demo02 {

    public static void main(String[] args) {

        String str1 = "abc";
        str1 += "xyz";
        System.out.println(str1);



        StringBuilder sb1 = new StringBuilder("abc");
        sb1.append("xyz");
        System.out.println(sb1);

    }

}
