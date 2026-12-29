package com.itcast.loop;
/*
    利用while循环计算出，一张0.01毫米厚度的纸张折叠几次后，厚度可以超过珠穆朗玛峰的高度
    利用for循环计算出，一张0.01毫米厚度的纸张折叠几次后，厚度可以超过珠穆朗玛峰的高度
* */
public class WhileAndForDemo2 {
    public static void main(String[] args) {
//         把0.01毫米转换为米，即0.01毫米=0.0001米
        double thickness = 0.0001;
        int count = 0;
        while (thickness <= 8848.86) {
            thickness *= 2;
            count++;
        }
        System.out.println("需要折叠" + count + "次，才能超过珠穆朗玛峰的高度");
//        for (double thickness = 0.0001, count = 0; thickness <= 8848.86; thickness *= 2, count++) {
//            System.out.println("需要折叠" + count + "次，才能超过珠穆朗玛峰的高度");
//        }
    }
}
