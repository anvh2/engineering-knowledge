package main

// import (
// 	"math/rand"
// 	"testing"
// 	"time"

// 	"github.com/stretchr/testify/assert"
// )

// func TestMyPow(t *testing.T) {
// 	res := myPow(2, 3)
// 	assert.Equal(t, float64(8), res)
// }

// // only run my func with the single loop, so it use 1 goroutine for this benchmark.
// func BenchmarkMyPow(b *testing.B) {
// 	rand.New(rand.NewSource(time.Now().UnixMilli()))
// 	b.Run("my_pow", func(b *testing.B) {
// 		res := myPow(2, 3)
// 		assert.Equal(b, float64(8), res)
// 	})
// }

// // creates many goroutines and run it parallel, each goroutine only run func myPow 1 time.
// func BenchmarkMyPowParallel(b *testing.B) {
// 	// setup code block
// 	// ...

// 	rand.New(rand.NewSource(time.Now().UnixMilli())) // prepare difference iput every run
// 	b.ResetTimer()                                   // reset setup block

// 	// run benchmark parallel
// 	b.RunParallel(func(p *testing.PB) {
// 		for p.Next() {
// 			res := myPow(2, 3)
// 			assert.Equal(b, float64(8), res)
// 		}
// 	})
// }
