package com.itdai.array;

public class Demo04 {
    public static void main(String[] args) {

        int[] arr = {10, 20, 30, 40, 50,1,2,3};
        //使用普通for循环： 快捷键 数组名.fori
        //遍历以上数组, 获取每一个元素使用  0-4
        //获取数组长度的属性: length
        for(int i = 0;i <= arr.length-1;i++){
            System.out.println(arr[i]);
        }

        System.out.println("========================");

        //使用增强for循环遍历数组   快捷键： 数组名.for
        for(int value:arr){
            System.out.println(value);
        }


    }
}
