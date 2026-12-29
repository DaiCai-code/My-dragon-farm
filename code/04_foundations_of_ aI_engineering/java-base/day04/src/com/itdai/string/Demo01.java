package com.itdai.string;

public class Demo01 {
    public static void main(String[] args) {


        String str1 = new String();
        System.out.println(str1);
        String s1 = ""; //推荐
        System.out.println(s1);


        String str2 = new String("abc");
        System.out.println(str2);
        String s2 = "abc"; //推荐
        System.out.println(s2);

        System.out.println("================");

        byte[] bytes = {97,98,99}; //a   b   c
        String str3 = new String(bytes);
        System.out.println(str3);

        System.out.println("================");

        char[] chars = {'x','y','z'};
        String str4 = new String(chars);
        System.out.println(str4);

    }
}
