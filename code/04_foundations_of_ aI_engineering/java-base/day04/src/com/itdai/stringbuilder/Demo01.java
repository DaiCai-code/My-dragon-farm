package com.itdai.stringbuilder;

public class Demo01 {

    public static void main(String[] args) {

        //StringBuilder 是可变的字符序列: 在原有值的基础上更新数据
        StringBuilder sb1 = new StringBuilder();
        System.out.println(sb1);

        StringBuilder sb2 = new StringBuilder("abcxyz");
        System.out.println(sb2);

        sb2.append(10);
        System.out.println(sb2);
        sb2.append("fghj");
        System.out.println(sb2);

        sb2.reverse();
        System.out.println(sb2);

        String string = sb2.toString();
        System.out.println(string);



    }
}
