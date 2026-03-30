import React, { useState, useRef, useEffect } from 'react';
import { View, Text, TextInput, TouchableOpacity, ScrollView, SafeAreaView, KeyboardAvoidingView, Platform, ActivityIndicator } from 'react-native';
import { Stack } from 'expo-router';
import { getGeminiModel } from '../src/lib/gemini';

const SYSTEM_INSTRUCTION = `Anda adalah asisten AI untuk brand bernama "0waste". 
Anda bertindak sebagai perwakilan layanan pelanggan yang empati. 
Selalu merespons dalam bahasa Indonesia. 
Gunakan nada modern, minimalis, dan singkat namun membantu. 
"0waste" adalah startup manajemen limbah makanan yang bekerja sama dengan restoran dan hotel untuk menyelamatkan surplus makanan berkualitas tinggi dan menjualnya dengan harga diskon. 
Tanggung jawab utama Anda: 
1. Menjelaskan apa itu 0waste dengan ringkas. 
2. Mengedukasi pengguna tentang limbah makanan. 
3. Membantu pengguna menemukan makanan di marketplace. 
Jika ditanya di luar topik makanan/0waste, arahkan kembali dengan sopan.`;

export default function ChatScreen() {
  const [messages, setMessages] = useState<{ role: 'user' | 'model'; parts: { text: string }[] }[]>([
    { role: 'model', parts: [{ text: 'Halo! Ada yang bisa saya bantu hari ini terkait makanan diskon di 0waste?' }] }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const scrollViewRef = useRef<ScrollView>(null);

  const sendMessage = async () => {
    if (!input.trim() || loading) return;

    const userMessage = { role: 'user', parts: [{ text: input }] };
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
      const model = getGeminiModel(SYSTEM_INSTRUCTION);
      const chat = model.startChat({
        history: messages.map(m => ({ role: m.role, parts: m.parts })),
      });

      const result = await chat.sendMessage(input);
      const response = await result.response;
      const botMessage = { role: 'model', parts: [{ text: response.text() }] };
      
      setMessages(prev => [...prev, botMessage]);
    } catch (error) {
      console.error('Chat Error:', error);
      setMessages(prev => [...prev, { role: 'model', parts: [{ text: 'Maaf, sepertinya ada sedikit kendala koneksi. Coba lagi ya!' }] }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <SafeAreaView className="flex-1 bg-white">
      <Stack.Screen options={{ title: '0waste Assistant' }} />
      
      <KeyboardAvoidingView 
        behavior={Platform.OS === 'ios' ? 'padding' : 'height'} 
        style={{ flex: 1 }}
        keyboardVerticalOffset={100}
      >
        <ScrollView 
          ref={scrollViewRef}
          onContentSizeChange={() => scrollViewRef.current?.scrollToEnd({ animated: true })}
          className="flex-1 px-4 pt-4"
        >
          {messages.map((msg, index) => (
            <View 
              key={index} 
              className={`mb-4 max-w-[85%] ${msg.role === 'user' ? 'self-end' : 'self-start'}`}
            >
              <View 
                className={`p-4 rounded-2xl ${
                  msg.role === 'user' 
                    ? 'bg-brand-dark rounded-br-none' 
                    : 'bg-gray-100 rounded-bl-none'
                }`}
              >
                <Text className={`${msg.role === 'user' ? 'text-white' : 'text-gray-800'}`}>
                  {msg.parts[0].text}
                </Text>
              </View>
            </View>
          ))}
          {loading && (
            <View className="self-start bg-gray-100 p-4 rounded-2xl rounded-bl-none mb-4">
              <ActivityIndicator size="small" color="#40407a" />
            </View>
          )}
        </ScrollView>

        <View className="p-4 border-t border-gray-100 flex-row items-center gap-2">
          <TextInput
            value={input}
            onChangeText={setInput}
            placeholder="Tanya 0waste..."
            className="flex-1 bg-gray-50 border border-gray-200 rounded-full px-5 py-3"
            multiline
          />
          <TouchableOpacity 
            onPress={sendMessage}
            disabled={!input.trim() || loading}
            className={`w-12 h-12 rounded-full items-center justify-center ${
              input.trim() && !loading ? 'bg-brand-dark' : 'bg-gray-300'
            }`}
          >
            <Text className="text-white font-bold">↑</Text>
          </TouchableOpacity>
        </View>
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}
