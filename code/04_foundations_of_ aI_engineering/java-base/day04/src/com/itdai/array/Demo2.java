package com.itdai.array;

public class Demo2 {
    public static void main(String[] args) {

        int [] arr1 = {1,2,3,4,5};

        String [] arr2 = {"张三","李四","王五"};

        double [] arr3 = {1.1,2.2,3.3,4.4,5.5};

        for (int i = 0; i < arr2.length; i++) {
            System.out.println(arr2[i]);
        }

        for (double v : arr3) {
            System.out.println(v);
        }

        for (int i : arr1) {
            System.out.println(i);
        }
    }
}
