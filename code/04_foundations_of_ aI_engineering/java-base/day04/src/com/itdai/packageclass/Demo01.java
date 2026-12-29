package com.itdai.packageclass;

public class Demo01 {
    public static void main(String[] args) {

        //基本类型:
        int a = 10;
        System.out.println(a);

        //定义包装类对象：来存储整数
        Integer in = Integer.valueOf(10);//将基本类型的数据，转为引用类型的对象
        System.out.println(in);

        int i = in.intValue();//将引用类型的对象，转为基本类型的数据
        System.out.println(i);

        String s1 = "100";
        int x = Integer.parseInt(s1);//将字符串类型的整数，转为基本类型的整数
        System.out.println(x);


        //将基本类型的小数，转为包装类的对象
        Double dou = Double.valueOf(1.1);
        System.out.println(dou);

    }
}
