package com.itdai.list;

import java.util.ArrayList;
import java.util.Iterator;

public class Demo03 {
    public static void main(String[] args) {

        ArrayList<String> list1 = new ArrayList<>();
        list1.add("马哥");
        list1.add("梅超风");
        list1.add("梅军建");
        list1.add("林青霞");
        list1.add("何锦涛");
        //第一种遍历方式: 使用普通for循环
        for(int i = 0; i < list1.size();i++){
            System.out.println(list1.get(i));
        }
        System.out.println("=======================");
        //第二种遍历方式:使用增强for
        for(String str:list1){
            System.out.println(str);
        }
        System.out.println("=======================");
        //第三种遍历方式: 使用迭代器遍历
        Iterator<String> it = list1.iterator();
        while(it.hasNext()){
            String value = it.next();
            System.out.println(value);
        }

        System.out.println("=======================");
        //第四种遍历方式: 使用Lambda表达式
        list1.forEach(str -> System.out.println(str));
    }
}
