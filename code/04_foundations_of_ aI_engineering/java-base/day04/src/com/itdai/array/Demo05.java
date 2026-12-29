package com.itdai.array;

public class Demo05 {
    public static void main(String[] args) {



        int[] arr = {10, 20, 30, 40, 50,10,10};

//        如果访问的索引不在正确范围内: 会出现数组索引越界异常
//        arr[10] = 100;
//        System.out.println(arr[10]);

        System.out.println(arr); //[I@10f87f48
        arr = null;
        System.out.println(arr);//null

//        如果访问数组元素时,该数组中存储的地址为null,会出现:空指针异常
//        System.out.println(arr[0]);


    }
}
