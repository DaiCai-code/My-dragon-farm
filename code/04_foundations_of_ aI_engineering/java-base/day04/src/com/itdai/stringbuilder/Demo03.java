package com.itdai.stringbuilder;

public class Demo03 {

    public static void main(String[] args) {

        StringBuilder sb1 = new StringBuilder();
        long startTime = System.currentTimeMillis();//获取当前时间的毫秒值
        for(int i = 1;i <= 100000;i++){
            sb1.append(i);
        }
        long endTime = System.currentTimeMillis();//获取当前时间的毫秒值
        System.out.println(endTime - startTime);
    }

    private static void strSub() {
        String str1 = "";
        long startTime = System.currentTimeMillis();//获取当前时间的毫秒值
        for(int i = 1;i <= 100000;i++){
            str1 += i;
        }
        long endTime = System.currentTimeMillis();//获取当前时间的毫秒值
        System.out.println(endTime - startTime);
    }
}
