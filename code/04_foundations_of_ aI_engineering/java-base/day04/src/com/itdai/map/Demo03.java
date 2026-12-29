package com.itdai.map;

import java.util.HashMap;
import java.util.Iterator;
import java.util.Map;
import java.util.Set;

public class Demo03 {
    public static void main(String[] args) {

        HashMap<String,Double> hm = new HashMap<>();
        hm.put("张三",99.8);
        hm.put("李四",89.8);
        hm.put("王五",69.8);
        hm.put("赵六",79.8);

        //第一种遍历方式: 先获取每个元素的key ,再根据key获取对应的value
        Set<String> keys = hm.keySet();
        for(String key:keys){
            Double value = hm.get(key);
            System.out.println("key = " + key + ", value = "+ value);
        }

        System.out.println("=========================");
        //第二种遍历方式: 使用entrySet遍历
        //entrySet: 将map集合中的键值对,封装为一个个Entry类对象存储
        Set<Map.Entry<String, Double>> sets = hm.entrySet();
        Iterator<Map.Entry<String, Double>> it = sets.iterator();
        while(it.hasNext()){
            Map.Entry<String, Double> en = it.next();
            String key = en.getKey();
            Double value = en.getValue();
            System.out.println("key = " + key + ", value = "+ value);
        }

        System.out.println("=========================");
        //第三种遍历方式: 使用Lambda表达式
        hm.forEach((k,v) -> System.out.println("key = " + k + ", value = "+ v));
    }
}
