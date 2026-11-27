package main

func main() {

}

// import (
// 	"fmt"
// 	"math"
// )

// func main() {
// 	fmt.Println(myPow(2, 8), math.Pow(2, 8))
// }

// func myPow(x float64, n int) float64 {
// 	if n == 0 {
// 		return 1
// 	}
// 	if n < 0 {
// 		x, n = 1/x, -n
// 	}
// 	ret := 1.0
// 	for n != 0 {
// 		if n&1 == 1 {
// 			ret *= x
// 		}
// 		x *= x
// 		n >>= 1
// 	}
// 	return ret
// }

// import (
// 	"fmt"
// )

// func sort(array []int) []int {
// 	if len(array) < 2 {
// 		return array
// 	}

// 	first := sort(array[:len(array)/2])
// 	second := sort(array[len(array)/2:])
// 	return merge(first, second)
// }

// func merge(first, second []int) []int {
// 	merged, firstIdx, secondIdx := make([]int, 0, len(first)+len(second)), 0, 0
// 	for firstIdx < len(first) && secondIdx < len(second) {
// 		if first[firstIdx] < second[secondIdx] {
// 			merged = append(merged, first[firstIdx])
// 			firstIdx++
// 		} else {
// 			merged = append(merged, second[secondIdx])
// 			secondIdx++
// 		}
// 	}
// 	if firstIdx < len(first) {
// 		merged = append(merged, first[firstIdx:]...)
// 	}
// 	if secondIdx < len(second) {
// 		merged = append(merged, second[secondIdx:]...)
// 	}
// 	return merged
// }

// func main() {
// 	arr := []int{5, 1, 6, 2, 4, 3}
// 	arr = sort(arr)
// 	fmt.Println(arr)
// }

// package main

// func main() {
// 	// fmt.Println(findKthLargest([]int{3, 2, 1, 5, 6, 4}, 2))
// 	// fmt.Println(leastInterval([]byte{'A', 'A', 'A', 'B', 'B', 'B'}, 2))
// 	// fmt.Println(findDuplicate([]int{1, 3, 4, 2, 2}))

// 	cache := Constructor(2)
// 	cache.Put(1, 1)
// 	cache.Put(2, 2)
// 	fmt.Println(cache.Get(1))
// 	cache.Put(3, 3)
// 	fmt.Println(cache.Get(2))
// 	cache.Put(4, 4)
// 	fmt.Println(cache.Get(1))
// 	fmt.Println(cache.Get(3))
// 	fmt.Println(cache.Get(4))

// 	fmt.Println(cache)
// }

type Node struct {
	key  int
	val  int
	next *Node
	prev *Node
}

type LRUCache struct {
	cap   int
	head  *Node
	tail  *Node
	cache map[int]*Node
}

func Constructor(capacity int) LRUCache {
	lru := LRUCache{
		cap:   capacity,
		head:  nil,
		tail:  nil,
		cache: make(map[int]*Node, capacity),
	}
	return lru
}

func (this *LRUCache) insert(node *Node) {
	if this.head == nil {
		this.head, this.tail = node, node
		return
	}
	node.prev = this.tail
	this.tail.next = node
	this.tail = node
}

func (this *LRUCache) remove(node *Node) {
	next, prev := node.next, node.prev
	if next != nil {
		next.prev = prev
	} else {
		node.prev = nil
		this.tail = prev
	}
	if prev != nil {
		prev.next = next
	} else {
		node.next = nil
		this.head = next
	}
}

func (this *LRUCache) Get(key int) int {
	node, ok := this.cache[key]
	if ok {
		this.remove(node)
		this.insert(node)
		return node.val
	}
	return -1
}

func (this *LRUCache) Put(key int, value int) {
	if node, ok := this.cache[key]; ok {
		this.remove(node)
	}
	this.cache[key] = &Node{key: key, val: value}
	this.insert(this.cache[key])
	if len(this.cache) > this.cap {
		head := this.head
		this.remove(this.head)
		delete(this.cache, head.key)
	}
}

func findDuplicate(nums []int) int {
	slow, fast := nums[0], nums[nums[0]]
	for slow != fast {
		slow = nums[slow]
		fast = nums[nums[fast]]
	}
	slow = 0
	for slow != fast {
		slow = nums[slow]
		fast = nums[fast]
	}
	return slow
}

// // func leastInterval(tasks []byte, n int) int {
// // 	maxFreq := 0
// // 	dict := make(map[byte]int)

// // 	for i := 0; i < len(tasks); i++ {
// // 		dict[tasks[i]]++
// // 		if dict[tasks[i]] > maxFreq {
// // 			maxFreq = dict[tasks[i]]
// // 		}
// // 	}

// // 	// No of idle slots depends on maxFreq task
// // 	res := (maxFreq - 1) * (n + 1)

// // 	// If there are tasks with equal freq, then time increases
// // 	for _, value := range dict {
// // 		if value == maxFreq {
// // 			res++
// // 		}
// // 	}

// // 	// special handling for n is very less, and array size is large
// // 	return max(res, len(tasks))
// // }

// // func max(a, b int) int {
// // 	if a > b {
// // 		return a
// // 	}
// // 	return b
// // }

type item struct {
	cnt  int
	idle int
}

func leastInterval(tasks []byte, n int) int {
	heap, cache, interval := make([]item, 26), make(map[byte]struct{}), 0
	for _, task := range tasks {
		heap[task-'A'].cnt++
		cache[task] = struct{}{}
	}
	for i := len(heap) / 2; i >= 0; i-- {
		heapifyDown(heap, i)
	}
	heap = heap[:len(cache)]
	for len(heap) > 0 {
		interval++
		root := heap[0]
		if root.idle == 0 || root.idle <= interval {
			pop(&heap)
			if root.cnt-1 > 0 {
				push(&heap, item{cnt: root.cnt - 1, idle: interval + n})
			}
		}
	}
	return interval
}

func pop(items *[]item) {
	(*items)[0] = (*items)[len(*items)-1]
	*items = (*items)[:len(*items)-1]
	heapifyDown(*items, 0)
}

func push(items *[]item, item item) {
	*items = append(*items, item)
	heapifyUp(*items, len(*items)-1)
}

func heapifyUp(items []item, idx int) {
	parent := (idx - 1) / 2
	for idx >= 0 && items[idx].cnt > items[parent].cnt {
		items[idx], items[parent] = items[parent], items[idx]
		idx = parent
		parent = (idx - 1) / 2
	}
}
func heapifyDown(items []item, idx int) {
	parent, left, right := idx, 2*idx+1, 2*idx+2
	if left < len(items) && items[left].cnt > items[parent].cnt {
		parent = left
	}
	if right < len(items) && items[right].cnt > items[parent].cnt {
		parent = right
	}
	if parent != idx {
		items[parent], items[idx] = items[idx], items[parent]
		heapifyDown(items, parent)
	}
}

// // func findKthLargest(nums []int, k int) int {
// // 	for i := len(nums) / 2; i >= 0; i-- {
// // 		heapify(nums, i)
// // 	}

// // 	for ; k > 1; k-- {
// // 		nums[0] = nums[len(nums)-1]
// // 		nums = nums[:len(nums)-1]
// // 		heapify(nums, 0)
// // 		fmt.Println(nums)
// // 	}
// // 	return nums[0]
// // }

// // func heapify(nums []int, idx int) {
// // 	largest, left, right := idx, 2*idx, 2*idx+1
// // 	if left < len(nums) && nums[left] > nums[largest] {
// // 		largest = left
// // 	}
// // 	if right < len(nums) && nums[right] > nums[largest] {
// // 		largest = right
// // 	}
// // 	if largest != idx {
// // 		nums[largest], nums[idx] = nums[idx], nums[largest]
// // 		heapify(nums, largest)
// // 	}
// // }

// type car struct {
// 	pos int
// 	spd int
// }

// func carFleet(target int, position []int, speed []int) int {
// 	cars := make([]car, 0, len(position))
// 	for i := 0; i < len(position); i++ {
// 		cars = append(cars, car{pos: position[i], spd: speed[i]})
// 	}
// 	sort.Slice(cars, func(i, j int) bool {
// 		return cars[i].pos < cars[j].pos
// 	})
// 	fleets := make([]float32, 0, len(cars))
// 	for i := len(cars) - 1; i >= 0; i-- {
// 		fleets = append(fleets, time(cars[i], target))
// 		if len(fleets) >= 2 && fleets[len(fleets)-1] <= fleets[len(fleets)-2] {
// 			fleets = fleets[:len(fleets)-1]
// 		}
// 	}
// 	return len(fleets)
// }
// func time(c car, target int) float32 {
// 	return float32(target-c.pos) / float32(c.spd)
// }

// type minHeap [][]int

// func (h minHeap) Len() int { return len(h) }
// func (h minHeap) Less(i, j int) bool {
// 	return square(h[i][0])+square(h[i][1]) < square(h[j][0])+square(h[j][1])
// }
// func (h minHeap) Swap(i, j int)       { h[i], h[j] = h[j], h[i] }
// func (h *minHeap) Push(x interface{}) { *h = append(*h, x.([]int)) }
// func (h *minHeap) Pop() interface{} {
// 	old := (*h)[len(*h)-1]
// 	*h = (*h)[:len(*h)-1]
// 	return old
// }

// func kClosest(points [][]int, k int) [][]int {
// 	minHeap := minHeap(points)
// 	heap.Init(&minHeap)
// 	result := make([][]int, 0, k)
// 	for k > 0 {
// 		point := heap.Pop(&minHeap).([]int)
// 		result = append(result, point)
// 	}
// 	return result
// }

// func square(x int) int {
// 	return x * x
// }

// // func main() {
// // 	points := [][]int{{1, 3}, {-2, 2}}
// // 	fmt.Println(kClosest(points, 1))
// // }

// // package main

// // import (
// // 	"container/heap"
// // 	"fmt"
// // 	"strconv"
// // )

// // type minHeap [][]int

// // func (h minHeap) Len() int { return len(h) }
// // func (h minHeap) Less(i, j int) bool {
// // 	return pw(h[i][0])+pw(h[i][1]) < pw(h[j][0])+pw(h[j][1])
// // }
// // func (h minHeap) Swap(i, j int)       { h[i], h[j] = h[j], h[i] }
// // func (h *minHeap) Push(x interface{}) { *h = append(*h, x.([]int)) }
// // func (h *minHeap) Pop() interface{} {
// // 	old := (*h)[len(*h)-1]
// // 	*h = (*h)[:len(*h)-1]
// // 	return old
// // }

// // func kClosest(points [][]int, k int) [][]int {
// // 	minHeap := minHeap(points)
// // 	heap.Init(&minHeap)
// // 	result := make([][]int, 0, k)
// // 	for k > 0 {
// // 		point := heap.Pop(&minHeap).([]int)
// // 		result = append(result, point)
// // 	}
// // 	return result
// // }

// // func pw(x int) int {
// // 	return x * x
// // }

// // type IntHeap []int

// // func (h IntHeap) Len() int            { return len(h) }
// // func (h IntHeap) Less(i, j int) bool  { return h[i] < h[j] }
// // func (h IntHeap) Swap(i, j int)       { h[i], h[j] = h[j], h[i] }
// // func (h *IntHeap) Push(x interface{}) { *h = append(*h, x.(int)) }
// // func (h *IntHeap) Pop() interface{} {
// // 	old := *h
// // 	n := len(old)
// // 	x := old[n-1]
// // 	*h = old[:n-1]
// // 	return x
// // }

// // func main() {
// // 	nums := []int{4, 5, 8, 2}
// // 	minHeap := IntHeap(nums)
// // 	heap.Init(&minHeap)
// // 	for len(minHeap) > 3 {
// // 		heap.Pop(&minHeap)
// // 	}

// // 	fmt.Println(minHeap)

// // 	heap.Push(&minHeap, 3)
// // 	if len(minHeap) > 3 {
// // 		heap.Pop(&minHeap)
// // 	}

// // 	fmt.Println(minHeap)

// // 	heap.Push(&minHeap, 5)
// // 	if len(minHeap) > 3 {
// // 		heap.Pop(&minHeap)
// // 	}

// // 	fmt.Println(minHeap)

// // 	heap.Push(&minHeap, 10)
// // 	if len(minHeap) > 3 {
// // 		heap.Pop(&minHeap)
// // 	}

// // 	fmt.Println(minHeap)

// // 	heap.Push(&minHeap, 9)
// // 	if len(minHeap) > 3 {
// // 		heap.Pop(&minHeap)
// // 	}

// // 	fmt.Println(minHeap)

// // 	heap.Push(&minHeap, 4)
// // 	if len(minHeap) > 3 {
// // 		heap.Pop(&minHeap)
// // 	}

// // 	fmt.Println(minHeap)

// // 	fmt.Println("========")

// // 	nums = []int{4, 5, 8, 2}
// // 	for i := len(nums) / 2; i >= 0; i-- {
// // 		heapifyDown(nums, i)
// // 	}

// // 	for len(nums) > 3 {
// // 		pop(&nums)
// // 	}

// // 	fmt.Println(nums)

// // 	push(&nums, 3)
// // 	if len(nums) > 3 {
// // 		pop(&nums)
// // 	}

// // 	fmt.Println(nums)

// // 	push(&nums, 5)
// // 	if len(nums) > 3 {
// // 		pop(&nums)
// // 	}

// // 	fmt.Println(nums)

// // 	push(&nums, 10)
// // 	if len(nums) > 3 {
// // 		pop(&nums)
// // 	}

// // 	fmt.Println(nums)

// // 	push(&nums, 9)
// // 	if len(nums) > 3 {
// // 		pop(&nums)
// // 	}

// // 	fmt.Println(nums)

// // 	push(&nums, 4)
// // 	if len(nums) > 3 {
// // 		pop(&nums)
// // 	}

// // 	fmt.Println(nums)
// // }

// // func heapifyDown(nums []int, idx int) {
// // 	smallest, left, right := idx, 2*idx+1, 2*idx+2
// // 	// check if left or right is greater than smallest
// // 	if left < len(nums) && nums[left] < nums[smallest] {
// // 		smallest = left
// // 	}
// // 	if right < len(nums) && nums[right] < nums[smallest] {
// // 		smallest = right
// // 	}
// // 	if smallest != idx {
// // 		nums[smallest], nums[idx] = nums[idx], nums[smallest]
// // 		heapifyDown(nums, smallest)
// // 	}
// // }

// // func heapifyUp(nums []int, idx int) {
// // 	parent := (idx - 1) / 2

// // 	for idx >= 0 && nums[idx] < nums[parent] {
// // 		nums[idx], nums[parent] = nums[parent], nums[idx]
// // 		idx = parent
// // 		parent = (idx - 1) / 2
// // 	}
// // }

// // func push(nums *[]int, val int) {
// // 	*nums = append(*nums, val)
// // 	heapifyUp(*nums, len(*nums)-1)
// // }

// // func pop(nums *[]int) (int, bool) {
// // 	if len(*nums) == 0 {
// // 		return 0, false
// // 	}
// // 	val := (*nums)[0]
// // 	(*nums)[0] = (*nums)[len(*nums)-1]
// // 	*nums = (*nums)[:len(*nums)-1]
// // 	heapifyDown(*nums, 0)
// // 	return val, true
// // }

// // // func main() {
// // // 	kl := Constructor(3, []int{4, 5, 8, 2})
// // // 	kl.Add(3)
// // // 	fmt.Println(kl.nums)
// // // 	kl.Add(5)
// // // 	fmt.Println(kl.nums)
// // // 	kl.Add(10)
// // // 	fmt.Println(kl.nums)
// // // 	kl.Add(9)
// // // 	fmt.Println(kl.nums)
// // // 	kl.Add(4)
// // // 	fmt.Println(kl.nums)
// // // }

// // type KthLargest struct {
// // 	nums []int
// // 	kth  int
// // }

// // // func Constructor(k int, nums []int) KthLargest {
// // // 	sort.Slice(nums, func(i, j int) bool {
// // // 		return nums[i] > nums[j]
// // // 	})
// // // 	return KthLargest{
// // // 		nums: nums,
// // // 		kth:  k,
// // // 	}
// // // }

// // func (this *KthLargest) Add(val int) int {
// // 	left, right := 0, len(this.nums)-1
// // 	this.nums = append(this.nums, val)
// // 	insertIdx := len(this.nums) - 1
// // 	for left <= right {
// // 		middle := (left + right) / 2
// // 		if this.nums[middle] == val {
// // 			insertIdx = middle
// // 			break
// // 		} else if this.nums[middle] < val {
// // 			right = middle - 1
// // 			insertIdx = middle
// // 		} else {
// // 			left = middle + 1
// // 			insertIdx = middle + 1
// // 		}
// // 	}

// // 	for i := len(this.nums) - 1; i > insertIdx; i-- {
// // 		this.nums[i] = this.nums[i-1]
// // 	}
// // 	this.nums[insertIdx] = val
// // 	return this.nums[this.kth-1]
// // }

// // /**
// //  * Your KthLargest object will be instantiated and called as such:
// //  * obj := Constructor(k, nums);
// //  * param_1 := obj.Add(val);
// //  */

// // // func main() {
// // // 	root := &TreeNode{
// // // 		Val: 1,
// // // 		Left: &TreeNode{
// // // 			Val: 2,
// // // 			Left: &TreeNode{
// // // 				Val: 4,
// // // 			},
// // // 			Right: &TreeNode{
// // // 				Val: 5,
// // // 			},
// // // 		},
// // // 		Right: &TreeNode{
// // // 			Val: 3,
// // // 		},
// // // 	}
// // // 	fmt.Println(diameterOfBinaryTree(root))
// // // }

// // func diameterOfBinaryTree(root *TreeNode) int {
// // 	max := 0
// // 	dfs(root, &max)
// // 	return max
// // }

// // func dfs(root *TreeNode, max *int) int {
// // 	if root == nil {
// // 		return 0
// // 	}
// // 	left := dfs(root.Left, max)
// // 	right := dfs(root.Right, max)
// // 	*max = findMax(*max, left+right)
// // 	return findMax(left, right) + 1
// // }

// // func findMax(a, b int) int {
// // 	if a > b {
// // 		return a
// // 	}
// // 	return b
// // }

// // func addTwoNumbers(l1 *ListNode, l2 *ListNode) *ListNode {
// // 	list, carry := &ListNode{}, 0
// // 	current, prev := list, list
// // 	for l1 != nil || l2 != nil {
// // 		sum := carry
// // 		if l1 != nil {
// // 			sum += l1.Val
// // 			l1 = l1.Next
// // 		}
// // 		if l2 != nil {
// // 			sum += l2.Val
// // 			l2 = l2.Next
// // 		}
// // 		carry = sum / 10
// // 		sum = sum % 10
// // 		current.Val = sum
// // 		current.Next = &ListNode{}
// // 		prev = current
// // 		current = current.Next
// // 	}
// // 	if carry != 0 {
// // 		current.Val += carry
// // 	}
// // 	if current.Val == 0 {
// // 		prev.Next = nil
// // 	}
// // 	return list
// // }

// // func evalRPN(tokens []string) int {
// // 	stack, length := make([]string, 0, len(tokens)), 0
// // 	for _, token := range tokens {
// // 		if isOperator(token) {
// // 			a, _ := strconv.Atoi(stack[length-1])
// // 			b, _ := strconv.Atoi(stack[length-2])
// // 			stack = stack[:length-2]
// // 			res := 0
// // 			switch token {
// // 			case "+":
// // 				res = b + a
// // 			case "-":
// // 				res = b - a
// // 			case "*":
// // 				res = b * a
// // 			case "/":
// // 				res = b / a
// // 			}
// // 			stack[length] = fmt.Sprintf("%d", res)
// // 		} else {
// // 			stack[length] = token
// // 			length++
// // 		}
// // 	}
// // 	result, _ := strconv.Atoi(stack[0])
// // 	return result
// // }

// // func isOperator(token string) bool {
// // 	return token == "+" || token == "-" || token == "*" || token == "/"
// // }

// // func characterReplacement(s string, k int) int {
// // 	count := map[byte]int{}
// // 	longest, lastIdx := 0, 0
// // 	maxf := 0
// // 	for idx := range s {
// // 		count[s[idx]]++
// // 		maxf := max(maxf, count[s[idx]])
// // 		if (idx-lastIdx+1)-maxf > k {
// // 			count[s[idx]]--
// // 			lastIdx++
// // 		}
// // 		longest = max(longest, idx-lastIdx+1)
// // 	}
// // 	return longest
// // }

// // func max(a, b int) int {
// // 	if a > b {
// // 		return a
// // 	}
// // 	return b
// // }

// // // func characterReplacement(s string, k int) int {
// // // 	longest, lastDiff, letters := 0, 0, make([]byte, 0, len(s))
// // // 	counter := k
// // // 	for i := 0; i < len(s); i++ {
// // // 		letters = append(letters, s[i])
// // // 		if s[i] != letters[0] {
// // // 			if lastDiff == 0 {
// // // 				lastDiff = i
// // // 			}
// // // 			if counter > 0 {
// // // 				counter--
// // // 			} else {
// // // 				// reset
// // // 				letters = make([]byte, 0, len(s))
// // // 				i, lastDiff, counter = lastDiff-1, 0, k
// // // 			}
// // // 		}
// // // 		long := len(letters)
// // // 		if long > longest {
// // // 			longest = long
// // // 		}
// // // 	}
// // // 	return longest
// // // }

// // func sortArray(nums []int) []int {
// // 	if len(nums) <= 1 {
// // 		return nums
// // 	}
// // 	return quickSort(nums, 0, len(nums)-1)
// // }

// // func quickSort(nums []int, low, hight int) []int {
// // 	if low < hight {
// // 		var pi int
// // 		nums, pi = partition(nums, low, hight)
// // 		nums = quickSort(nums, low, pi-1)
// // 		nums = quickSort(nums, pi+1, hight)
// // 	}
// // 	return nums
// // }

// // func partition(nums []int, low, hight int) ([]int, int) {
// // 	pivot, pi := nums[hight], low
// // 	for i := low; i < hight; i++ {
// // 		if nums[i] < pivot {
// // 			nums[i], nums[pi] = nums[pi], nums[i]
// // 			pi++
// // 		}
// // 	}
// // 	nums[hight], nums[pi] = nums[pi], nums[hight]
// // 	return nums, pi
// // }

// // func lengthOfLongestSubstring(s string) int {
// // 	longest, lastIdx, cache := 0, 0, make(map[byte]bool)
// // 	for currIdx := range s {
// // 		for cache[s[currIdx]] {
// // 			delete(cache, s[lastIdx])
// // 			lastIdx++
// // 		}
// // 		cache[s[currIdx]] = true
// // 		long := currIdx - lastIdx + 1
// // 		if long > longest {
// // 			longest = long
// // 		}
// // 	}
// // 	return longest
// // }

// // // func lengthOfLongestSubstring(s string) int {
// // // 	longest, current, cache := 0, make([]rune, 0, len(s)), make(map[rune]bool)
// // // 	for i, c := range s {
// // // 		// if idx, ok := cache[c]; ok && idx >= 0 {
// // // 		// 	if idx+1 < len(current) {
// // // 		// 		current = current[idx+1 : i]
// // // 		// 	} else {
// // // 		// 		for _, r := range current {
// // // 		// 			cache[r] = -1
// // // 		// 		}
// // // 		// 		current = current[:0]
// // // 		// 	}
// // // 		// }
// // // 		if cache[c] {

// // // 		}
// // // 		current = append(current, c)
// // // 		cache[c] = true
// // // 		if len(current) > longest {
// // // 			longest = len(current)
// // // 		}
// // // 	}
// // // 	return longest
// // // }

// // func maxProfit(prices []int) int {
// // 	minPrice, maxProfit := prices[0], 0
// // 	for _, price := range prices {
// // 		if price < minPrice {
// // 			minPrice = price
// // 		} else if price-minPrice > maxProfit {
// // 			maxProfit = price - minPrice
// // 		}
// // 	}
// // 	return maxProfit
// // }

// // // func main() {
// // // 	node := &ListNode{
// // // 		Val: 2,
// // // 	}
// // // 	head := &ListNode{
// // // 		Val:  1,
// // // 		Next: node,
// // // 	}
// // // 	// node.Next = head

// // // 	fmt.Println(hasCycle(head))
// // // }

// // // func hasCycle(head *ListNode) bool {
// // // 	current := head
// // // 	for current != nil {
// // // 		next := current.Next
// // // 		for next != nil {
// // // 			if next == current {
// // // 				return true
// // // 			}
// // // 			next = next.Next
// // // 		}
// // // 		current = current.Next
// // // 	}
// // // 	return false
// // // }

// // // func main() {
// // // 	node1 := &Node{
// // // 		Val: 1,
// // // 	}
// // // 	node2 := &Node{
// // // 		Val: 2,
// // // 	}
// // // 	node1.Next = node2
// // // 	node1.Random = node2
// // // 	node2.Random = node2

// // // 	head := node1
// // // 	node := copyRandomList(head)
// // // 	traverseRandomList(node)
// // // }

// // func traverseRandomList(node *Node) {
// // 	if node == nil {
// // 		return
// // 	}
// // 	fmt.Println(node.Val)
// // 	traverseRandomList(node.Next)
// // }

// // type Node struct {
// // 	Val    int
// // 	Next   *Node
// // 	Random *Node
// // }

// // func copyRandomList(head *Node) *Node {
// // 	copied := map[*Node]*Node{}
// // 	current := head
// // 	for current != nil {
// // 		copied[current] = &Node{
// // 			Val: current.Val,
// // 		}
// // 		current = current.Next
// // 	}
// // 	current = head
// // 	for current != nil {
// // 		node := copied[current]
// // 		node.Next = copied[current.Next]
// // 		node.Random = copied[current.Random]
// // 	}
// // 	return copied[head]
// // }

// // // func copyRandomList(head *Node) *Node {
// // // 	copied := map[*Node]bool{}
// // // 	random := map[*Node]*Node{}
// // // 	current := head
// // // 	for current != nil {
// // // 		if ok := copied[current]; ok {
// // // 			continue
// // // 		}
// // // 		next := &Node{
// // // 			Val:  current.Val,
// // // 			Next: current.Next,
// // // 		}
// // // 		if current.Random != nil {
// // // 			if ok := copied[current.Random]; ok {
// // // 				next.Random = current.Random.Next
// // // 			} else {
// // // 				random[next] = current
// // // 			}
// // // 		}
// // // 		current.Next = next
// // // 		current = current.Next.Next
// // // 	}

// // // 	for copied, current := range random {
// // // 		copied.Random = current.Next
// // // 	}

// // // 	current = head
// // // 	newHead := head.Next
// // // 	current2 := newHead
// // // 	for current.Next.Next != nil {
// // // 		current.Next = current.Next.Next
// // // 		current = current.Next
// // // 		current2.Next = current.Next
// // // 		current2 = current2.Next
// // // 	}
// // // 	current.Next = nil

// // // 	return newHead
// // // }

// // // func main() {
// // // 	trie := NewTrieNode()
// // // 	trie.Insert("and")
// // // 	trie.Insert("ant")

// // // 	fmt.Println(trie.Search("ant"))
// // // 	fmt.Println(trie.StartsWith("ab"))
// // // }

// // type Trie struct {
// // 	Children    [26]*Trie
// // 	IsEndOfWord bool
// // }

// // func NewTrieNode() Trie {
// // 	return Trie{
// // 		Children:    [26]*Trie{},
// // 		IsEndOfWord: false,
// // 	}
// // }

// // func traverse(root *Trie, prefix string) {
// // 	if root == nil {
// // 		return
// // 	}
// // 	if root.IsEndOfWord {
// // 		fmt.Println(prefix)
// // 	}
// // 	for idx, child := range root.Children {
// // 		traverse(child, prefix+string(rune(idx+'a')))
// // 	}
// // }

// // func (this *Trie) Insert(word string) {
// // 	current := this
// // 	for _, char := range word {
// // 		if current.Children[char-'a'] == nil {
// // 			newNode := NewTrieNode()
// // 			current.Children[char-'a'] = &newNode
// // 		}
// // 		current = current.Children[char-'a']
// // 	}
// // 	current.IsEndOfWord = true
// // }

// // func (this *Trie) Search(word string) bool {
// // 	current := this
// // 	for _, char := range word {
// // 		if current.Children[char-'a'] == nil {
// // 			return false
// // 		}
// // 		current = current.Children[char-'a']
// // 	}
// // 	return current.IsEndOfWord
// // }

// // func (this *Trie) StartsWith(prefix string) bool {
// // 	current := this
// // 	for _, char := range prefix {
// // 		if current.Children[char-'a'] == nil {
// // 			return false
// // 		}
// // 		current = current.Children[char-'a']
// // 	}
// // 	return true
// // }

// // func reverseBits(num uint32) uint32 {
// // 	var res uint32
// // 	for n := 31; n >= 0; n-- {
// // 		last := num & 1
// // 		num = num >> 1
// // 		res = (res << 1) | last
// // 	}
// // 	return res
// // }

// // func topKFrequent(nums []int, k int) []int {
// // 	counter := map[int]int{}
// // 	for _, num := range nums {
// // 		counter[num]++
// // 	}
// // 	bucket := make([][]int, len(nums)+1)
// // 	for key, val := range counter {
// // 		bucket[val] = append(bucket[val], key)
// // 	}
// // 	result := make([]int, 0, k)
// // 	for i := len(bucket) - 1; i >= 0; i-- {
// // 		for _, val := range bucket[i] {
// // 			if k > 0 {
// // 				result = append(result, val)
// // 				k--
// // 			} else {
// // 				return result
// // 			}
// // 		}
// // 	}
// // 	return result
// // }

// // func minEatingSpeed(piles []int, h int) int {
// // 	minSpeed, maxSpeed := 1, int(10e9)

// // 	for minSpeed < maxSpeed {
// // 		middle, eatTime := (minSpeed+maxSpeed)/2, 0

// // 		for _, banana := range piles {
// // 			eatTime += banana / middle
// // 			if banana%middle != 0 {
// // 				eatTime++
// // 			}
// // 		}
// // 		if eatTime <= h {
// // 			maxSpeed = middle
// // 		} else {
// // 			minSpeed = middle + 1
// // 		}
// // 	}
// // 	return minSpeed
// // }

// // func hammingWeight(num uint32) int {
// // 	counter := 0
// // 	for i := 0; i <= 32; i++ {
// // 		bit := (num >> i) & 1
// // 		if bit == 1 {
// // 			counter++
// // 		}
// // 	}
// // 	return counter
// // }

// // func climbUseDP(n int) int {
// // 	cache := make([]int, n+1)
// // 	cache[0] = 0
// // 	cache[1] = 1
// // 	cache[2] = 2

// // 	for i := 2; i < n+1; i++ {
// // 		cache[i] = cache[i-1] + cache[i-2]
// // 	}

// // 	return cache[n]
// // }

// // func climbStairsFibonacci(n int) int {
// // 	a, b := 1, 1
// // 	for ; n > 1; n-- {
// // 		a, b = b, a+b
// // 	}
// // 	return b
// // }

// // func climbStairs(n int) int {
// // 	count := 0
// // 	return climb(count, n)
// // }

// // func climb(count, n int) int {
// // 	if n == 0 {
// // 		return count
// // 	}
// // 	climb(count+1, n-1)
// // 	if n >= 2 {
// // 		climb(count+1, n-2)
// // 	}
// // 	return count
// // }

// // // func main() {
// // // 	list1 := &ListNode{
// // // 		Val: 2,
// // // 		Next: &ListNode{
// // // 			Val: 2,
// // // 			Next: &ListNode{
// // // 				Val: 4,
// // // 			},
// // // 		},
// // // 	}
// // // 	list2 := &ListNode{
// // // 		Val: 1,
// // // 		Next: &ListNode{
// // // 			Val: 3,
// // // 			Next: &ListNode{
// // // 				Val: 4,
// // // 			},
// // // 		},
// // // 	}
// // // 	merge := dynamicMergeTwoLists(list1, list2)
// // // 	fmt.Println(merge)
// // // }

// // func dynamicMergeTwoLists(list1 *ListNode, list2 *ListNode) *ListNode {
// // 	if list1 == nil {
// // 		return list2
// // 	}
// // 	if list2 == nil {
// // 		return list1
// // 	}

// // 	if list1.Val <= list2.Val {
// // 		list1.Next = dynamicMergeTwoLists(list1.Next, list2)
// // 		return list1
// // 	} else {
// // 		list2.Next = dynamicMergeTwoLists(list1, list2.Next)
// // 		return list2
// // 	}
// // }

// // func mergeTwoLists(list1 *ListNode, list2 *ListNode) *ListNode {
// // 	merge := &ListNode{}
// // 	current := merge
// // 	for list1 != nil && list2 != nil {
// // 		if list1.Val <= list2.Val {
// // 			current.Next = list1
// // 			list1 = list1.Next
// // 		} else {
// // 			current.Next = list2
// // 			list2 = list2.Next
// // 		}
// // 		current = current.Next
// // 	}
// // 	if list1 != nil {
// // 		current.Next = list1
// // 	} else if list2 != nil {
// // 		current.Next = list2
// // 	}
// // 	return merge.Next
// // }

// // type TreeNode struct {
// // 	Val   int
// // 	Left  *TreeNode
// // 	Right *TreeNode
// // }

// // func invertTree(root *TreeNode) *TreeNode {
// // 	if root == nil {
// // 		return root
// // 	}

// // 	if root.Left != nil && root.Right != nil {
// // 		Left := root.Left
// // 		root.Left = root.Right
// // 		root.Right = Left
// // 		invertTree(root.Left)
// // 		invertTree(root.Right)
// // 		return root
// // 	}

// // 	if root.Left != nil {
// // 		invertTree(root.Left)
// // 		return root
// // 	}

// // 	if root.Right != nil {
// // 		invertTree(root.Right)
// // 		return root
// // 	}

// // 	return root
// // }

// // type ListNode struct {
// // 	Val  int
// // 	Next *ListNode
// // }

// // func reorderList(head *ListNode) {
// // 	nums := []int{head.Val}
// // 	current := head.Next
// // 	for current != nil {
// // 		nums = append(nums, current.Val)
// // 		current = current.Next
// // 	}

// // 	fmt.Println(nums)

// // 	current = head.Next
// // 	for i := 1; current != nil; i++ {
// // 		if i%2 == 0 {
// // 			current.Val = nums[i/2]
// // 		} else {
// // 			current.Val = nums[len(nums)-(i/2+1)]
// // 		}
// // 		current = current.Next
// // 	}
// // }

// // func search(nums []int, target int) int {
// // 	left, right := 0, len(nums)-1
// // 	for left < right {
// // 		middle := nums[(left+right)/2]
// // 		if target == middle {
// // 			return (left + right) / 2
// // 		} else if target > middle {
// // 			left = (left+right)/2 + 1
// // 		} else {
// // 			right = (left+right)/2 - 1
// // 		}
// // 	}
// // 	return 0
// // }

// // type MinStack struct {
// // 	top *StackNode
// // 	min int
// // }

// // type StackNode struct {
// // 	value   int
// // 	next    *StackNode
// // 	lastmin int
// // }

// // // func Constructor() MinStack {
// // // 	return MinStack{}
// // // }

// // func (this *MinStack) Push(val int) {
// // 	newNode := &StackNode{value: val, next: this.top, lastmin: this.min}
// // 	this.top = newNode
// // 	if this.top == nil {
// // 		this.min = val
// // 	}
// // 	if this.top.value < this.min {
// // 		this.min = this.top.value
// // 	}
// // }

// // func (this *MinStack) Pop() {
// // 	if this.top.next == nil {
// // 		this.top = nil
// // 		return
// // 	}
// // 	this.min = this.top.lastmin
// // 	*this.top = *this.top.next
// // }

// // func (this *MinStack) Top() int {
// // 	if this.top == nil {
// // 		return 0
// // 	}
// // 	return this.top.value
// // }

// // func (this *MinStack) GetMin() int {
// // 	return this.min
// // }

// // func generateParenthesis(n int) []string {
// // 	parentheses := []string{}
// // 	backtrack(&parentheses, []byte{}, 0, 0, n)
// // 	return parentheses
// // }

// // func backtrack(parentheses *[]string, stack []byte, open, close, n int) {
// // 	if len(stack) == 2*n {
// // 		*parentheses = append(*parentheses, string(stack))
// // 		return
// // 	}

// // 	if open < n {
// // 		stack = append(stack, '(')
// // 		backtrack(parentheses, stack, open+1, close, n)
// // 		stack = stack[:len(stack)-1]
// // 	}

// // 	if close < open {
// // 		stack = append(stack, ')')
// // 		backtrack(parentheses, stack, open, close+1, n)
// // 		stack = stack[:len(stack)-1]
// // 	}
// // }

// // func isValid(s string) bool {
// // 	if len(s)%2 != 0 {
// // 		return false
// // 	}

// // 	characters := map[byte]int8{'(': 1, ')': -1, '{': 2, '}': -2, '[': 3, ']': -3}

// // 	stack := []int8{}

// // 	for i := 0; i < len(s); i++ {
// // 		if characters[s[i]] > 0 {
// // 			stack = append(stack, characters[s[i]])
// // 		} else {
// // 			if len(stack) == 0 {
// // 				return false
// // 			}
// // 			if stack[len(stack)-1]+characters[s[i]] != 0 {
// // 				return false
// // 			}
// // 			stack = stack[:len(stack)-1]
// // 		}
// // 	}

// // 	return len(stack) == 0
// // }

// // func isAnagram(s string, t string) bool {
// // 	schecker := map[rune]int32{}
// // 	tchecker := map[rune]int32{}

// // 	for _, v := range s {
// // 		schecker[v]++
// // 	}

// // 	for _, v := range t {
// // 		tchecker[v]++
// // 	}

// // 	fmt.Println(schecker, tchecker)

// // 	for k, v := range schecker {
// // 		if v != tchecker[k] {
// // 			return false
// // 		}
// // 	}

// // 	for k, v := range tchecker {
// // 		if v != schecker[k] {
// // 			return false
// // 		}
// // 	}

// // 	return true
// // }

// // func trap(height []int) int {
// // 	left, right, water := 0, len(height)-1, 0

// // 	for left < right {
// // 		if height[left] == 0 {
// // 			left++
// // 			continue
// // 		}
// // 		if height[right] == 0 {
// // 			right--
// // 			continue
// // 		}
// // 		for i := left + 1; i < right; i++ {
// // 			// fmt.Println(i, left, right, height[i], height[left])
// // 			if height[i] < height[left] {
// // 				left++
// // 			} else {
// // 				minHeight := min(height[left], height[i])
// // 				// fmt.Println(minHeight, height[left], height[i])
// // 				for j := left + 1; j < i; j++ {
// // 					water += minHeight - height[j]
// // 				}
// // 				fmt.Println(i)
// // 				left = i
// // 				break
// // 			}
// // 		}
// // 		for i := right - 1; i >= left; i++ {
// // 			if height[i] < height[right] {
// // 				right--
// // 			} else {
// // 				minHeight := min(height[right], height[i])
// // 				for j := i + 1; j < right; j++ {
// // 					water += minHeight - height[j]
// // 				}
// // 				right = i
// // 				break
// // 			}
// // 		}
// // 	}

// // 	return water
// // }

// // func min(x, y int) int {
// // 	if x < y {
// // 		return x
// // 	}
// // 	return y
// // }
