package com.itdai.packageclass;

public class Demo02 {
    public static void main(String[] args) {



        Integer in = Integer.valueOf(10);//装箱

        Integer in2 = 10;//自动装箱

        int i = in.intValue(); //拆箱

        int i2 = in2;  //自动拆箱


        //先自动拆箱 和 100相加 ,将和再自动装箱使用Integer存储结果
        Integer sum = in2 + 100;   // in2 => int  10   + 100   = 110  = >Integer
    }
}
