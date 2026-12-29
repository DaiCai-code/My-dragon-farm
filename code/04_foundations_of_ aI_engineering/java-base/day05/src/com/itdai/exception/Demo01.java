package com.itdai.exception;

import java.io.FileInputStream;
import java.io.FileNotFoundException;

public class Demo01 {
    public static void main(String[] args) throws FileNotFoundException {
        show();

    }

    public static void show () throws FileNotFoundException {
        FileInputStream fis = new FileInputStream("a.txt");
    }
}
