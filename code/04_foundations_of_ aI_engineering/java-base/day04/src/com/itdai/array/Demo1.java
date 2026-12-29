package com.itdai.array;

public class Demo1 {
    public static void main(String[] args) {

        //简写
        int[] arr1 = {1,23,4,34,2312,3,231,23};
        //完全写法
        double[] arr2 = new double[]{1.1, 2.2, 3.3, 4.4, 5.5};
        //动态
        String [] arr3 = new String[5];

        arr3[0] = "张三";
        arr3[1] = "李四";
        arr3[2] = "王五";
        arr3[3] = "赵六";
        arr3[4] = "孙七";

        for (int i = 0; i < arr3.length; i++) {
            System.out.println(arr3[i]);
        }

    }
}
