package com.itdai.string;

public class Demo02 {

    public static final String NAME = "张三";//自定义常量

    public static void main(String[] args) {

        //使用new创建的字符串，在堆内存中通过对象来维护
        String str1 = new String("abc");
        System.out.println(str1.toString());

        //使用常量创建的字符串,在堆内存中的常量池中维护
        String str2 = "abc"; //字面值常量
        System.out.println(str2);

        //== ：比较引用类型的变量时，比较的是两个变量中存储的地址
        System.out.println(str1 == str2);//false

        //equals: 默认被String类重写，比较的是两个变量的属性值
        System.out.println(str1.equals(str2));//true

    }
}
