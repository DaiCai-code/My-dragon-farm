package com.itdai.array;

public class Demo02 {
    public static void main(String[] args) {

        //访问数组: 数组名[索引]  0-length-1

        int[] arr = {10, 20, 30, 40, 50};
        System.out.println(arr[0]);
        System.out.println(arr[1]);
        System.out.println(arr[2]);
        System.out.println(arr[3]);
        System.out.println(arr[4]);

        System.out.println("===================");

        double[] arr2 = new double[3];
        arr2[0] = 1.1;
        arr2[1] = 1.2;
        arr2[2] = 1.3;

        System.out.println(arr2[0]);
        System.out.println(arr2[1]);
        System.out.println(arr2[2]);

    }
}
