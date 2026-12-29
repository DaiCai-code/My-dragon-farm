package com.itheima;


import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

//固定注解: SpringBoot启动类上固定注解：标注当前类为启动类
@SpringBootApplication
public class QuickStartApp {
    public static void main(String[] args) {
        //启动SpringBoot应用
        SpringApplication.run(QuickStartApp.class, args);
    }
}
