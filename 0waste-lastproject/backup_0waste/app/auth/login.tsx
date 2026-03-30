import React, { useState } from 'react';
import { View, Text, TextInput, TouchableOpacity, SafeAreaView, KeyboardAvoidingView, Platform, Alert, ActivityIndicator } from 'react-native';
import { supabase } from '../../src/lib/supabase';
import { Stack, useRouter, Link } from 'expo-router';

export default function LoginScreen() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const router = useRouter();

  async function signInWithEmail() {
    setLoading(true);
    const { error } = await supabase.auth.signInWithPassword({
      email: email,
      password: password,
    });

    if (error) {
      Alert.alert('Gagal Masuk', error.message);
    } else {
      router.replace('/');
    }
    setLoading(false);
  }

  return (
    <SafeAreaView className="flex-1 bg-white">
      <Stack.Screen options={{ title: 'Masuk Ke 0waste', headerShown: false }} />
      <KeyboardAvoidingView 
        behavior={Platform.OS === 'ios' ? 'padding' : 'height'} 
        className="flex-1 px-8 justify-center"
      >
        <View className="items-center mb-10">
          <Text className="text-5xl mb-2">🍱</Text>
          <Text className="text-3xl font-black text-brand-dark">Selamat Datang</Text>
          <Text className="text-gray-500 text-center mt-2">Selamatkan makanan, selamatkan bumi.</Text>
        </View>

        <View className="gap-4">
          <View>
            <Text className="text-gray-700 font-bold mb-2 ml-1">Email</Text>
            <TextInput
              className="bg-gray-50 border border-gray-200 rounded-2xl px-5 py-4 text-gray-800"
              placeholder="nama@email.com"
              autoCapitalize="none"
              value={email}
              onChangeText={setEmail}
            />
          </View>

          <View>
            <Text className="text-gray-700 font-bold mb-2 ml-1">Password</Text>
            <TextInput
              className="bg-gray-50 border border-gray-200 rounded-2xl px-5 py-4 text-gray-800"
              placeholder="Minimal 6 karakter"
              secureTextEntry
              value={password}
              onChangeText={setPassword}
            />
          </View>

          <TouchableOpacity 
            className={`bg-brand-dark py-4 rounded-2xl items-center mt-4 ${loading ? 'opacity-70' : ''}`}
            onPress={signInWithEmail}
            disabled={loading}
          >
            {loading ? (
              <ActivityIndicator color="white" />
            ) : (
              <Text className="text-white font-bold text-lg">Masuk Sekarang</Text>
            )}
          </TouchableOpacity>

          <View className="flex-row justify-center mt-6">
            <Text className="text-gray-500">Belum punya akun? </Text>
            <Link href="/auth/register" asChild>
              <TouchableOpacity>
                <Text className="text-brand-dark font-bold">Daftar Di Sini</Text>
              </TouchableOpacity>
            </Link>
          </View>
        </View>
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}
