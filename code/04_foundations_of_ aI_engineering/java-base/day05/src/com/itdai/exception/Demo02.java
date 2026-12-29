package com.itdai.exception;

import java.io.FileInputStream;
import java.io.FileNotFoundException;

public class Demo02 {
    public static void main(String[] args) {


        try {
            FileInputStream fis = new FileInputStream("a.txt");
        } catch (FileNotFoundException e) {
            System.out.println("文件未找到" + e.getMessage());
        }
        System.out.println("程序继续执行");
    }
}
